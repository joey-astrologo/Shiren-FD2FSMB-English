-- Resume the 1F journal saved by kron.lua. Never supply the blessing itself.
return function(phase, press, shot, hook, ram, log, fail, now)
  local role = tonumber(phase:sub(-1))
  local function set(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
  local function word(a) return ram(a)+256*ram(a+1) end
  local function at(t,fn)
    emu.addEventCallback(function() if now()==t then fn() end end,emu.eventType.endFrame)
  end
  -- Keep both text lines above the blinking page arrow.
  local function message(t,name) shot(t,name,15,181,225,32) end
  local function form()
    log("form",table.concat({ram(0x87BC),ram(0xD3CE),ram(0x899B),word(0x8943),ram(0x8604)}," "))
  end
  local origin = 20+64*17
  local function move(i,delta)
    local src = ram(0x85B5+i)+64*ram(0x85C9+i)
    local dst = origin+delta
    if ram(0x85A1+i)~=1 or ram(0x945F+src)~=i or ram(0x945F+dst)~=128 then
      return fail("unexpected Mamul or occupied tile")
    end
    set(0x945F+src,128) set(0x945F+dst,i)
    set(0x85B5+i,dst%64) set(0x85C9+i,dst//64)
  end
  local function stairs()
    if ram(0x9EDF+origin+1)~=128 then return fail("occupied stair tile") end
    set(0x9EDF+origin+1,0x83)
  end
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  at(1602,function()
    if ram(0xD52E)~=role or ram(0xD5F9)~=9 or ram(0x85C8)~=20 or ram(0x85DC)~=17
       or ram(0x8654)~=0 or ram(0x8972)~=255 then return fail("unexpected 1F journal") end
    for i=0,18 do set(0x86E1+i,180) end
    if role==3 then form() end
  end)

  if phase:match("^ally") then
    local function party()
      local members = {}
      for i=0,18 do
        local id = ram(0x85A1+i)
        if (id==103 or id==97 or id==80) and ram(0x85F1+i)>0 then
          members[#members+1] = id.."/"..ram(0x85F1+i)
        end
      end
      log("party",#members==0 and "none" or table.concat(members," "))
    end
    -- Substitute Food God Shrine 1F at floor entry, before actor generation.
    hook(0xC60AB1,function()
      if now()>1800 and now()<1950 then
        set(0xD5EE,2) set(0xD5EC,1) set(0xD5FE,1) set(0xD5F0,0) set(0xD5F1,0)
      end
    end)
    at(1610,function() party() stairs() end)
    press(1670,"right") press(1810,"a")
    shot(1950,"shrine",16,66,224,28)
    at(2350,party)
    if role==0 then return 2400 end
    press(2420,"right") press(2510,"a")
    shot(2650,"oryu",15,148,225,20)
    return 2700
  end

  if phase:match("^trap") then
    local i = 11
    at(1620,function()
      move(i,2)
      set(0x86E1+i,0) set(0x8731+i,0) set(0x9EDF+origin+1,0xE6)
    end)
    press(1670,"wait",1) press(1850,"a")
    at(1940,function()
      log("trap",table.concat({ram(0x85B5+i),ram(0x85C9+i),ram(0x8641+i),
                               ram(0x86E1+i),ram(0x8654)}," "))
    end)
    if role==1 then message(1990,"sleep") end
    return 2000
  end

  if not phase:match("^gear") then
    press(1660,"wait",58)
    at(2000,function()
      form()
      local food = ({zero3=0,low3=50})[phase]
      if food then set(0x8943,food) set(0x8944,0) end
    end)
    press(2100,"x") press(2230,"down") press(2350,"a")
    message(2450,"prompt")
    if phase=="zero3" then at(2480,form) return 2500 end
    if phase~="stay3" then press(2550,"down") end
    shot(2610,"choice",171,44,71,34)
    press(2680,"a")
    at(2850,form)
    if phase~="stay3" then message(2850,"human") end
    return 2900
  end

  -- Convert two existing items into a Katana +6 and Bronze Shield +8.
  at(1620,function()
    local drop = 0x9EDF+origin-64
    if ram(drop)~=125 or ram(0x894F)~=119 or ram(0x8950)~=255 then
      return fail("unexpected equipment fixture")
    end
    set(drop,128)
    for n,slot in ipairs({119,125}) do
      set(0x894E+n,slot) set(0x8B8C+slot,n==1 and 3 or 23)
      set(0x8C0C+slot,0x28) set(0x8C8C+slot,n==1 and 6 or 8)
      for field=0x8D0C,0x928C,128 do set(field+slot,0) end
    end
  end)
  local sword,shield
  hook(0x4641A2,function() sword=emu.getState()["cpu.a"]&255 end)
  hook(0x4E642F,function() shield=emu.getState()["cpu.a"]&255 end)
  local function stats(t,name)
    shot(t,name,20,149,216,50)
    at(t,function()
      log("gear",table.concat({ram(0x8970),ram(0x8971),sword,shield,ram(0x8654)}," "))
    end)
  end
  press(1640,"x") press(1770,"a") press(1860,"a") press(1950,"a")
  press(2130,"x") press(2230,"a") press(2300,"down") press(2390,"a") press(2500,"a")
  press(2710,"x") stats(2760,"equipped")
  if role==2 then return 2800 end
  if role==3 then
    press(2820,"right") press(2900,"down") press(2970,"a") press(3090,"a")
    shot(3260,"human",15,45,222,50) at(3260,form)
    for t=3280,3540,100 do press(t,"b") end
    press(3750,"wait",58)
    press(4030,"x") press(4180,"right") press(4250,"down") press(4330,"a") press(4470,"a")
    shot(4620,"mamul",15,45,222,50) at(4620,form)
    for t=4690,4920,100 do press(t,"b") end
    press(5040,"wait",60) at(5300,form)
    return 5350
  end

  press(2820,"b")
  at(2890,function()
    move(11,1) move(13,-1)
    set(0x85F1+11,1) set(0x85F1+13,1)
  end)
  -- Force the hit roll only. Damage, EXP and awakening are native.
  hook(0xC228B8,function() if now()>=2890 then set(0,ram(1)-1) end end)
  local function combat()
    log("combat",table.concat({ram(0x8654),ram(0xD3C6),ram(0xD433)&128}," "))
  end
  press(2920,"right") press(2990,"a") at(3020,combat)
  for t=3160,3650,160 do press(t,"a") end
  message(3260,"defeat")
  press(3840,"left") press(3910,"a") at(3980,combat)
  for t=4080,4700,160 do press(t,"a") end
  press(4870,"x") stats(4940,"after")
  if role~=4 then return 5000 end
  message(3420,"awakening") message(4300,"super")
  press(5020,"b") at(5100,stairs)
  press(5150,"right") press(5290,"a")
  at(5850,function() combat() log("floor",ram(0xD5F2)) end)
  press(5900,"x") stats(5980,"reset")
  return 6100
end
