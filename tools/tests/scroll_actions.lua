-- Detonate through Slippery on private copies of Impasse Valley 1F.
return function(phase,press,shot,hook,ram,log,fail,now)
  local test,suffix=phase:match("^(%a+)(%d*)$")
  local n=tonumber(suffix)
  local kind=assert(({blast=99,room=100,house=101,confuse=102,throw=103,read=103,
                      lost=105,heaven=106,earth=107,pull=109,slip=110})[test])
  local other=({heaven=3,earth=23,pull=n})[test] or 175
  local equip=({heaven=0x8970,earth=0x8971})[test]
  local start=20+64*17
  local function set(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
  local function at(t,fn)
    emu.addEventCallback(function() if now()==t then fn() end end,emu.eventType.endFrame)
  end
  local function record(key,...) log(key,table.concat({...}," ")) end
  local function message(t,name) shot(t,name,15,180,225,34) end
  local function bag()
    record("bag",ram(0x894F),ram(0x8950),ram(0x8B8C+119),ram(0x8B8C+125))
  end
  local function move(i,x)
    local src=0x945F+ram(0x85B5+i)+64*ram(0x85C9+i)
    local dst=0x945F+x+64*17
    if ram(0x85A1+i)~=1 or ram(src)~=i or ram(dst)~=128 or ram(0xA95F+x+64*17)~=1 then
      return fail("unexpected Mamul or room")
    end
    set(src,128) set(dst,i) set(0x85B5+i,x) set(0x85C9+i,17) set(0x87BD+i,1)
  end
  local function floor()
    local traps,items,actors,open=0,0,0,0
    for p=0,2687 do
      local tile=ram(0x9EDF+p)
      if tile>=192 then traps=traps+1 elseif tile<128 then items=items+1 end
      if ram(0x945F+p)<19 then actors=actors+1 end
      if ram(0xA95F+p)==0 then open=open+1 end
    end
    record("floor",traps,items,actors,open,ram(0xA95F+start+3))
  end
  local function explored()
    -- Use the Light replay's remote blue map region, above the starting room.
    local screen,blue=emu.getScreenBuffer(),0
    for y=55,82 do for x=136,175 do
      local p=screen[1+y*256+x]
      local r,g,b=(p>>16)&255,(p>>8)&255,p&255
      if b>g and g>r and b-r>=24 then blue=blue+1 end
    end end
    log("blue",blue)
  end
  local function combat()
    record("combat",ram(0x8604),ram(0x85FC),ram(0x85FE),ram(0x8654),ram(0x8996))
  end
  local function confused()
    record("confused",ram(0x86C4),ram(0x86C6),ram(0x86C3),ram(0x85C0),ram(0x85D4))
  end
  local function gear() record("gear",ram(equip),ram(0x8C8C+125),ram(0x8C0C+125)&0x40) end
  local function pot()
    record("pot",ram(0x8C8C+125),ram(0x8E0C+125),ram(0x9EDF+start),ram(0x8B8C+124))
  end
  local function pickup()
    record("pickup",ram(0xD5F2),ram(0x89B6),ram(0x85C8),ram(0x85DC),ram(0x9EDF+start+1),ram(0x894F))
  end

  hook(0xC30295,function()
    if now()>=1590 then return end
    if ram(0)==175 then set(0,kind) set(1,0) set(2,0)
    elseif ram(0)==97 then set(0,other) set(1,3) set(2,0) end
  end)
  hook(0x4A4680,function() record("damage",ram(0),ram(2)) end)
  if test=="room" then hook(0xC3214B,function() log("route",ram(0)) end) end
  at(1602,function()
    local tile=0x9EDF+start-64
    if ram(0x85C8)~=20 or ram(0x85DC)~=17 or ram(0xD5EE)~=10 or ram(0xD5F2)~=1
       or ram(0x894F)~=119 or ram(0x8950)~=255 or ram(tile)~=125 or ram(0x9EDF+start+1)~=128
       or ram(0x8B8C+119)~=kind or ram(0x8B8C+125)~=other then return fail("unexpected fixture") end
    set(tile,128) set(test=="slip" and 0x9EDF+start+1 or 0x8950,125)
    for _,i in ipairs({kind,other}) do emu.write(0xB16800+i,1,emu.memType.snesMemory) end
    for i=0,18 do set(0x86E1+i,140) end
    if test=="blast" or test=="throw" or test=="confuse" then
      move(11,21)
      set(0x85FC,100) set(0x8610,100) set(0x873C,0)
      if test~="throw" then move(13,18) end
      if test=="blast" then set(0x8604,n) set(0x8618,100) end
      if test=="confuse" then set(0x86EC,0) confused() end
    end
    if test=="blast" or kind==103 then combat() end
    if test=="room" then set(0xD5EE,n) end -- compare route checks on identical terrain
    if test=="room" or test=="house" or test=="lost" then floor() end
    if test=="lost" then
      -- Read Light first, so there is a known explored area to forget.
      set(0x8B8C+119,88) set(0x8B8C+125,105) set(0x8C8C+125,0)
      emu.write(0xB16800+88,1,emu.memType.snesMemory)
    end
    if equip then
      set(equip,n==0 and 255 or 125) set(0x8D8C+125,1) set(0x8C8C+125,n)
      if n==2 then set(0x8C0C+125,0x68) end
      gear()
    end
    if test=="pull" then
      local found
      for a=0x9EDF,0xA95E do
        if ram(a)==124 then
          if found then return fail("duplicate item") end
          found=a
        end
      end
      if not found or ram(0x8B8C+124)~=176 then return fail("missing pot contents") end
      set(found,128) set(0x8E0C+125,124) set(0x8E0C+124,255)
      pot()
    end
    if test=="slip" then pickup() end
    bag()
  end)
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  press(1640,"x") press(1770,"a") press(1860,"a")
  shot(1910,"menu",23,46,166,test=="slip" and 16 or 32)
  if test=="throw" then press(1950,"down") press(2040,"a")
  else press(1950,"a") end
  at(2280,bag)
  if test=="blast" then
    at(1955,combat)
    message(2300,"read") press(2360,"a") message(2430,"damage")
    if n==3 then return 2520 end
    press(2620,"a") message(2690,"toast")
    return 2780
  elseif test=="room" then
    message(2140,"result") at(2280,floor)
  elseif test=="house" then
    at(1960,floor) message(2050,"house")
  elseif test=="confuse" then
    at(1955,confused) at(2280,confused) message(2240,"read")
  elseif test=="lost" then
    at(1625,explored) at(2280,explored) message(2270,"light")
    press(2400,"x") press(2520,"a") press(2620,"a") press(2730,"a")
    message(2880,"lost")
    at(2950,function() explored() floor() bag() end)
    return 3050
  elseif test=="read" then
    message(2140,"read") press(2360,"a") message(2450,"hint") at(2280,combat)
    return 2550
  elseif test=="throw" or test=="slip" then
    if test=="throw" then
      at(2050,combat) message(2140,"hit") press(2360,"a") message(2450,"banished")
    else
      message(2140,"slip") press(2330,"right") message(2410,"blocked")
      at(2520,pickup) press(2600,"left")
    end
    at(2780,function()
      if ram(0x85C8)~=20 or ram(0x85DC)~=17 or ram(0x9EDF+start-64)~=128 then
        return fail("unexpected stair position")
      end
      set(0x9EDF+start-64,0x83)
    end)
    press(2840,"up") press(3030,"a")
    at(3890,function()
      if test=="slip" then pickup() else
        local count=0
        for i=0,18 do if ram(0x85F1+i)>0 and ram(0x85A1+i)==1 then count=count+1 end end
        record("ban",ram(0xD5F2),ram(0x8996),count)
      end
    end)
    return 3950
  elseif equip then
    at(1955,gear)
    if n==0 then message(2140,"missing") else
      message(2140,"read") press(2360,"a") message(2440,"before")
      press(2610,"a") message(2690,"after")
      if n==2 then press(2870,"a") message(2940,"lifted") end
      return 3010
    end
  elseif test=="pull" then
    press(2070,"down") press(2160,"a") message(2270,"result") at(2280,pot)
  end
  return 2320
end
