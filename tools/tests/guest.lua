-- Continue inside Valley Inn after the Condor ending from results.lua.
return function(phase, press, shot, hook, ram, log, fail, now)
  local win = phase:match("^win_") or phase:match("^near_")
  local review = phase:match("^mark_")
  local function at(t,fn)
    emu.addEventCallback(function() if now()==t then fn() end end,emu.eventType.endFrame)
  end
  local function state()
    log("state",table.concat({ram(0xD5EE),ram(0xD5EC),ram(0xD5F2),ram(0xD5F9),
                              ram(0xD62C),ram(0x8604)}," "))
    local bag = {}
    for i=0,19 do
      local slot = ram(0x894F+i)
      if slot<128 then bag[#bag+1] = slot.."/"..ram(0x8B8C+slot) end
    end
    log("bag",#bag>0 and table.concat(bag," ") or "empty")
  end
  local function choose(t,index,height)
    -- The cursor numbers entries down the columns.
    for i=1,index%height do press(t+45*(i-1),"down") end
    for i=1,index//height do press(t+100+45*(i-1),"right") end
  end
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  press(1660,"left")
  at(1700,function()
    if ram(0x85C8)~=58 or ram(0x85DC)~=8 or ram(0xD2AB)&1~=1 then
      return fail("expected post-Condor journal in Valley Inn")
    end
    state()
  end)
  -- The locked comparison masks just the returned clear bit, leaving
  -- the journal intact. The other routes use the actual event state.
  hook(0x47218A,function()
    if phase=="locked" then emu.write(0,ram(0)&0xFE,emu.memType.snesWorkRam) end
    log("clear",ram(0)&1)
  end)
  hook(0x4721B3,function() log("answer",ram(0)) end)
  hook(0x4721E5,function() log("category",ram(0)) end)
  hook(0x472215,function() log("choice",ram(0)) end)
  hook(0x472281,function() log("destination",ram(0).." "..ram(1)) end)
  press(1780,"a")
  if phase=="locked" then
    shot(1910,"newcomer",15,147,225,52)
    press(1980,"a") shot(2160,"barkeep",15,147,225,53)
    return 2200
  end
  if phase=="no" then
    press(1930,"right") press(2000,"a")
    shot(2170,"declined",15,147,225,36)
    return 2250
  end
  press(1980,"a")
  if phase=="cancel" then
    shot(1910,"offer",15,147,225,52) shot(1911,"yes",154,44,90,19)
    shot(2240,"question",15,147,225,20)
    press(2300,"b") shot(2500,"declined",15,147,225,36)
    return 2570
  end
  local loss = phase:match("^loss_")
  local group,slot = phase:match("_(%d)_(%d)$")
  group,slot = tonumber(group) or 0,tonumber(slot) or 0
  choose(2110,group,3)
  if not (loss or win or review) and slot==0 then shot(2240,"categories",2,44,250,50) end
  press(2300,"a")
  if phase=="back" then
    press(2620,"b") shot(2750,"categories_again",2,44,250,50)
    press(2830,"b") shot(3020,"declined",15,147,225,36)
    return 3100
  end
  local height = ({3,1,3,3,2,3})[group+1]
  if review then
    shot(2510,"completed",9,44,238,16*height+1)
    return 2560
  end
  choose(2410,slot,height)
  if not (loss or win) then shot(2590,"selection",9,44,238,16*height+1) end
  press(2620,"a")
  if not (loss or win) and group==0 and slot==0 then shot(2750,"farewell",15,147,225,36) end
  hook(0xC5CCA5,function()
    if now()<2700 then return end
    log("title",emu.getState()["cpu.x"]//10)
    if loss or win then
      if ram(0xD5F9)==8 then shot(now()+55,"inn",0,65,256,32) end
    elseif phase=="guest_5_0" then
      -- Test Floor's bright side walls can register as white lettering.
      shot(now()+55,"arrival",3,65,250,32)
    else
      shot(now()+55,now()<3500 and "arrival" or "practice",0,65,256,32)
    end
  end)
  hook(0xC5CDB0,function() if now()>2700 then log("digit",emu.getState()["cpu.a"]) end end)
  at(3350,state)
  -- End one run in each category after arrival. Check for any attempt
  -- to write a ranked result even if the score would miss the board.
  if loss or win then
    hook(0x49BE00,function() fail("entered ranked result writer") end)
    hook(0xC6309E,function() fail("attempted score insertion") end)
  end
  local function stairs(t)
    local p=ram(0x85C8)+64*ram(0x85DC)
    for _,move in ipairs({{1,"right"},{-1,"left"},{64,"down"},{-64,"up"}}) do
      local z = p+move[1]
      if ram(0x945F+z)==128 and ram(0xA95F+z)<128 and ram(0x9EDF+z)==128 then
        emu.write(0x9EDF+z,0x83,emu.memType.snesWorkRam)
        press(t,move[2])
        return
      end
    end
    fail("no free adjacent space for stairs")
  end
  local function finish()
    return dofile(assert(os.getenv("FD2_GUEST_CLEAR")))(phase,press,shot,hook,ram,log,at,stairs)
  end
  if win and group~=2 then return finish() end
  local function hunger(t)
    at(t,function()
      emu.write(0x8604,1,emu.memType.snesWorkRam)
      emu.write(0x8943,0,emu.memType.snesWorkRam)
      emu.write(0x8944,0,emu.memType.snesWorkRam)
    end)
    press(t+80,"wait",35)
  end
  local function defeat(t)
    hunger(t)
    at(t+750,state)
    return t+820
  end
  if loss and group~=2 then return defeat(3420) end
  if group~=2 then return 3400 end

  -- Put a staircase next to Shiren on the preparation floor. The game
  -- selects the next floor using the actual choice made in the inn.
  at(3400,function()
    if ram(0xD5F9)~=153 or ram(0xD5F2)~=1 then
      return fail("unexpected practice floor")
    end
    if win then
      for j=0,18 do emu.write(0x86E1+j,180,emu.memType.snesWorkRam) end
    end
    stairs(3550)
  end)
  press(3730,"a")
  if not (loss or win) and slot==0 then shot(3650,"stairs",18,44,60,34) end
  at(4270,state)
  if win then return finish() end
  if loss then
    -- This 11F loadout includes a Revival Herb. Let it work normally
    -- before testing the return to town with no second herb.
    hunger(4340)
    shot(4540,"fell",15,181,225,20) press(4550,"a")
    shot(4640,"revived",15,181,225,20) at(4640,state)
    press(4730,"a")
    return defeat(4900)
  end
  shot(4270,"floor",13,14,38,17)
  return 4330
end
