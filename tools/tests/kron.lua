-- Valley Inn's second sign, then an ordinary walk to the first dungeon.
return function(phase, press, shot, hook, ram, log, fail, now)
  local function set(at,v) emu.write(at,v,emu.memType.snesWorkRam) end
  local function at(t,fn)
    emu.addEventCallback(function() if now()==t then fn() end end,emu.eventType.endFrame)
  end
  local function state()
    log("state",table.concat({ram(0xD5F9),ram(0xD5F2),ram(0xD2AB)&8,ram(0xD52E),
                              ram(0x8604)}," "))
  end
  if phase:match("^restore_") then
    for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
    at(1602,function()
      state()
      -- After reading the restored state, force starvation on the next turn.
      set(0x8604,1) set(0x8943,0) set(0x8944,0)
    end)
    press(1660,"wait",35)
    shot(3050,"score",19,182,216,33)
    return 3100
  end

  local locked = phase=="locked"
  local role = tonumber(phase:match("^choose_(%d)$"))
  assert(locked or role)
  -- Supply only the Fei clear bit at the first event-flag read. The
  -- interaction map is built before the scenery check at $46:3100.
  local supplied = false
  hook(0xC60512,function()
    if locked or supplied or ram(0)~=0x17 then return end
    supplied = true
    if ram(0xD2AB)&8~=0 then return fail("unexpected clear flag") end
    set(0xD2AB,ram(0xD2AB)|8)
  end)
  hook(0x463104,function() log("gate",ram(0)&8) end)
  hook(0x463200,function()
    if ram(0x85C8)~=31 or ram(0x85DC)~=18 then return fail("wrong sign position") end
    log("current",ram(0xD52E))
  end)
  hook(0x463227,function() log("choice",ram(0)) end)
  hook(0x463252,function() log("changed",ram(0xD52E)) end)
  press(940,"left")
  for _,t in ipairs({1100,1200,1300}) do press(t,"a") end
  press(1700,"road",402)
  at(2150,function()
    local p = 0x9EDF+30+17*64
    if ram(0xD5F9)~=8 or ram(p)~=0xA4 or ram(p+1)~=(locked and 0x80 or 0xA5) then
      fail("unexpected Valley Inn signs")
    end
  end)
  press(2170,"up")
  if locked then
    at(2240,function()
      if ram(0x85C8)~=31 or ram(0x85DC)~=17 then return fail("sign tile blocked") end
    end)
    press(2300,"x") press(2350,"up") press(2420,"a") press(2500,"up") press(2570,"a")
    shot(2640,"no_suspend",16,180,224,33)
    return 2700
  end

  local function choose(t,index,label)
    press(t,"a")
    if label then shot(t+100,label,16,180,224,33) end
    press(t+140,"a")
    if index then
      for i=1,index do press(t+260+30*i,"down") end
      if index==role then shot(t+420,"list",155,45,90,85) end
      if role==1 then shot(t+421,"prompt",16,180,224,30) end
      press(t+450,"a")
    else
      press(t+320,"b")
    end
  end
  local t = 2240
  if role==0 then
    -- Explicitly switch back from Trapper instead of accepting the default.
    choose(t,1)
    t = t+560
  end
  choose(t,role,role==1 and "initial" or nil)
  choose(t+560,nil,"current")
  t = t+1020
  press(t,"right",90)
  for _,dt in ipairs({240,370,500}) do press(t+dt,"a") end
  press(t+570,"swap",30) press(t+650,"right",30) press(t+770,"a")
  t = t+1320
  at(t-20,state)
  press(t,"x") press(t+50,"right") press(t+80,"down") press(t+120,"a")
  press(t+200,"up") press(t+270,"a")
  shot(t+490,"suspended",15,182,225,28)
  return t+500
end
