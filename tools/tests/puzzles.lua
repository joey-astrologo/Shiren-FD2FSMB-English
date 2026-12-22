-- Start inside Fei's house from the saved Final Problem ending.
return function(phase, press, shot, hook, ram, log, fail, now)
  local function at(t,fn)
    emu.addEventCallback(function() if now()==t then fn() end end,emu.eventType.endFrame)
  end
  local function state()
    log("state",table.concat({ram(0xD5EE),ram(0xD5EC),ram(0xD5F2),ram(0xD5F9),
                              ram(0x85C8),ram(0x85DC),ram(0xD2AB),ram(0xD2A8)}," "))
  end
  local function reward()
    local slot=ram(0x894F)
    if slot>=128 or ram(0x8950)~=255 then return fail("expected one puzzle reward") end
    log("reward",ram(0x8B8C+slot))
    state()
  end
  local function message(t,name) shot(t,name,15,148,225,34) end
  local function grid(t,name) shot(t,name,10,46,236,162) end
  local function title(t)
    shot(t,"title",0,65,256,32)
    shot(t+180,"hud",0,12,46,21)
    at(t+180,function()
      state()
      if ram(0x894F)~=255 then fail("carried inventory into puzzle") end
    end)
  end
  hook(0x475021,function()
    log("mark",emu.getState()["cpu.x"].." "..(emu.getState()["cpu.a"]&255))
  end)
  hook(0x47A2A0,function() log("increment",ram(0xD2AA)) end)
  hook(0xC5CDB0,function() if ram(0xD5F9)==72 then log("digit",ram(0)) end end)
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  at(1650,state)

  if phase=="one" then
    -- Supply only the three unrelated story clears. Fei must still show
    -- the introductory grid and the player must earn the first puzzle bit.
    hook(0xC14065,function()
      if now()<2000 then emu.write(0xD2AB,ram(0xD2AB)|7,emu.memType.snesWorkRam) end
    end)
    for t=1800,3550,250 do press(t,"a") end
    shot(3740,"invitation",14,147,227,52)
    press(3810,"a") grid(4000,"first_page") press(4110,"a")
    title(4315)
    -- Slip between the chickens, then follow the east and north walls.
    emu.addEventCallback(function()
      if now()>=4560 and now()<4564 then emu.setInput({up=true,left=true},0) end
    end,emu.eventType.inputPolled)
    press(4620,"left") press(4680,"up") press(4740,"right")
    press(4800,"up") press(4860,"right") press(4920,"up",258)
    press(5240,"left",350)
    at(5600,state) shot(5600,"stairs",18,44,60,34) press(5710,"a")
    message(6120,"solved") press(6200,"a")
    message(6380,"gift") press(6480,"a")
    at(6640,reward)
    return 6750
  end

  if phase=="hundred" then
    -- Decline Final Problem and ask again to unlock the two-page menu.
    press(1750,"a")
    for t=2000,3250,250 do press(t,"a") end
    shot(3420,"offer",14,147,227,52)
    press(3480,"b") press(3720,"a") press(3950,"a") press(4160,"a")
    shot(4350,"menu",110,46,132,65)
    press(4400,"down") press(4540,"a")
    press(4690,"up") press(4750,"left") grid(4830,"second_page")
    press(4860,"a") title(5065)

    -- Strike the wall to the north. The hidden Big Room trap clears
    -- the wall covering the staircase ten squares to the south.
    local function terrain()
      log("terrain",table.concat({ram(0xA95F+6+4*64),ram(0x9EDF+6+4*64),
                                  ram(0xA95F+6+14*64),ram(0x9EDF+6+14*64)}," "))
    end
    at(5300,terrain)
    press(5350,"up") press(5430,"a") press(5530,"up")
    shot(5700,"big_room",15,180,225,34) press(5750,"a")
    shot(5850,"visibility",15,180,225,18) press(6020,"a")
    at(6150,function() terrain() state() end)
    press(6260,"down",230)
    at(6600,state) shot(6600,"stairs",18,44,60,34) press(6670,"a")
    message(7080,"solved") press(7120,"a")
    message(7320,"gift") press(7390,"a")
    at(7550,reward)
    return 7620
  end
  -- Independent boots of the same two-clear journal. The game replays
  -- the last reward on resume without adding another solve.
  assert(phase=="review_1" or phase=="review_100")

  press(1750,"a")
  if phase=="review_100" then press(1990,"down") end
  press(2100,"a")
  shot(1950,"menu",110,46,132,65)
  grid(2350,"completed")
  at(2430,reward)
  return 2500
end
