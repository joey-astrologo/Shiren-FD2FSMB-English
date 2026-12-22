-- Use Trap > Step on a private 1F journal. Only set the starting conditions.
return function(phase, press, shot, hook, ram, log, fail, now)
  local kind=assert(({rice=12,spin=13,hunger=14,mirage=15,maker=16,
                      rock=17,rock20=17,spoil=18,grilled=18,slow=19,
                      large=20,large3=20,large4=20,large40=20})[phase])
  local function set(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
  local function at(t,fn)
    emu.addEventCallback(function() if now()==t then fn() end end,emu.eventType.endFrame)
  end
  local function message(t,name) shot(t,name,15,180,225,34) end
  local function record(key,...) log(key,table.concat({...}," ")) end
  local tile=0x9EDF+20+64*17
  local function state()
    record("state",ram(0x8604),ram(0x894F),ram(0x8B8C+119),
           ram(0x8943)+256*ram(0x8944),ram(0x8945)+256*ram(0x8946),ram(tile))
  end
  local function status()
    record("status",ram(0xD3B0),ram(0x899B),ram(0x87BC),ram(0x86CC),ram(0x86E0),ram(0x8998))
  end
  local waits=({rice=5,spin=5,mirage=12,slow=9})[phase]
  local floor={}
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  if phase=="grilled" then
    hook(0xC30295,function()
      if now()<1500 and ram(0)==175 then set(0,179) end
    end)
  elseif kind==17 then
    hook(0xC3D96E,function() record("bounds",ram(0x862C),ram(0),ram(1)) end)
    hook(0xC3D972,function() log("rolled",ram(0)) end)
  elseif kind==20 then
    hook(0xC3DD87,function() record("mine",ram(0),emu.getState()["cpu.y"]) end)
    hook(0xC3DD90,function() log("damage",ram(2)) end)
  end
  at(2070,function()
    if ram(0x85C8)~=20 or ram(0x85DC)~=17 or ram(0xD5F2)~=1 or ram(tile)~=128 then
      return fail("unexpected starting square")
    end
    set(tile,0xE0+kind)
    if waits then
      -- Keep other actors asleep while Shiren waits for natural recovery.
      for i=0,18 do set(0x86E1+i,160) end
      status()
    elseif kind==16 then
      for p=0x9EDF,0x9EDF+64*42-1 do floor[p]=ram(p) end
    elseif phase=="rock20" or phase=="large40" then
      set(0x8604,40) set(0x8618,40)
      if phase=="rock20" then set(0x862C,20) set(0x8640,20) end
    elseif phase=="large3" then set(0x8604,3)
    elseif phase=="large4" or kind==18 then set(0x8604,4) end
    state()
  end)
  press(2120,"x") press(2210,"down") press(2300,"a") press(2480,"a")
  at(2492,state)
  if waits then
    at(2492,status)
    message(2630,"trigger")
    if kind==12 then press(2780,"a") message(2840,"changed") end
    at(3000,status)
    for i=0,waits-1 do
      local t=3030+70*i
      press(t,"wait",4)
      at(t+50,status)
    end
    message(3030+70*waits,"recovered")
    return 3110+70*waits
  elseif kind==14 then
    message(2535,"hunger") at(2700,state)
  elseif kind==16 then
    message(2535,"created")
    at(2700,function()
      local added,kept=0,0
      for p,old in pairs(floor) do
        if p~=tile then
          if old==128 and ram(p)>=192 then added=added+1
          elseif ram(p)~=old then return fail("unexpected change at "..p)
          elseif old>=192 then kept=kept+1 end
        end
      end
      record("traps",added,kept)
    end)
  elseif phase=="large3" then
    message(2600,"damage") message(2680,"defeat")
  else
    message(2630,"trigger")
    press(2780,"a")
    message(2840,"effect")
    if kind==18 then
      press(3000,"x") press(3100,"a")
      shot(3200,"food",25,46,152,16)
      return 3250
    end
  end
  return 2950
end
