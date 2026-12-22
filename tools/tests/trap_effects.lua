-- Trigger visible traps through Trap > Step on a private first-floor journal.
-- Shiren's equipment, trap effects, enemy turns and item drops use game code.
return function(phase, press, shot, hook, ram, log, fail, now)
  local function set(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
  local function at(t,fn)
    emu.addEventCallback(function() if now()==t then fn() end end,emu.eventType.endFrame)
  end
  local function message(t,name) shot(t,name,15,180,225,34) end
  local function pos() return ram(0x85C8)+64*ram(0x85DC) end
  local function place(kind)
    local tile=0x9EDF+pos()
    if ram(tile)~=128 then return fail("trap would overwrite an occupied tile") end
    set(tile,0xE0+kind)
    log("trap",ram(tile))
  end
  local function location()
    log("location",table.concat({ram(0xD5EE),ram(0xD5F2),ram(0xD5F9),
                                 ram(0x85C8),ram(0x85DC),ram(0x8604)}," "))
  end
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  local route=({valley=10,pot=6,extra=5,extra_two=5})[phase]
  if route then
    -- Climb out of 1F. For the other dungeons, supply the route and
    -- floor before generation. Let the pitfall itself select the exit.
    local floor=phase=="extra" and 3 or 2
    hook(0xC60AB1,function()
      if route~=10 and now()>1800 and now()<1950 then
        set(0xD5EE,route) set(0xD5EC,floor) set(0xD5FE,floor)
        set(0xD5F0,0) set(0xD5F1,0)
      end
    end)
    at(1610,function()
      local p=pos()+1
      if ram(0x945F+p)~=128 or ram(0x9EDF+p)~=128 then return fail("occupied stair tile") end
      set(0x9EDF+p,0x83)
    end)
    press(1650,"right") press(1840,"a")
    at(2400,function() location() place(0) end)
    -- Compare Other > Info > Floor with the actual destination.
    press(2450,"x") press(2520,"right") press(2570,"down") press(2620,"a")
    press(2720,"a") press(2860,"right") press(2950,"a")
    shot(3040,"rule",15,78,218,18)
    press(3150,"b") press(3250,"b") press(3350,"b")
    press(3500,"x") press(3580,"down") press(3670,"a") press(3800,"a")
    message(3930,"pitfall")
    if route~=10 then shot(4180,"title",0,65,256,32) end
    if route==5 then message(4320,"house") end
    at(4550,location)
    return 4600
  end

  local kind=assert(({pitfall=0,bear=1,spring=2,poison=4,rust=5,sword=5,
                      sleep_gas=6,mine=7,trip=8,alarm=9,summon=10})[phase])
  if kind==5 then
    -- Replace the starting Big Rice Ball with a +2 Katana or Bronze Shield.
    hook(0xC30295,function()
      if now()<1500 and ram(0)==175 then set(0,phase=="sword" and 3 or 23) set(1,2) set(2,0) end
    end)
    press(1640,"x") press(1770,"a") press(1860,"a") press(1950,"a")
    message(2040,"equipped")
  end

  local start=20+64*17
  local function inventory()
    log("item",table.concat({ram(0x894F),ram(0x8B8C+119),ram(0x8C8C+119),
                             ram(0x8970),ram(0x8971),ram(0x9EDF+start+1)}," "))
  end
  local function monsters()
    local count,asleep=0,0
    for i=0,18 do
      local x,y=ram(0x85B5+i),ram(0x85C9+i)
      if x<64 and y<42 and ram(0x945F+x+64*y)==i then
        count=count+1
        if ram(0x8731+i)~=0 then asleep=asleep+1 end
        if math.abs(x-20)<=1 and math.abs(y-17)<=1 then
          log("adjacent",table.concat({ram(0x85A1+i),x,y}," "))
        end
      end
    end
    log("monsters",count.." "..asleep)
  end
  at(2070,function()
    if pos()~=start or ram(0xD5F2)~=1 then return fail("unexpected start") end
    location() place(kind)
    if kind==5 or kind==7 or kind==8 then inventory() end
    if kind>=9 then monsters() end
  end)
  press(2120,"x") press(2210,"down") press(2300,"a") press(2480,"a")
  if kind==0 then
    shot(2420,"step",45,69,86,16)
    message(2680,"damage")
  elseif kind==1 then
    message(2600,"caught")
    at(2520,function() log("hold",ram(0x8758)) end)
    -- Try moving east until Shiren actually changes squares.
    for t=2680,3080,100 do press(t,"right") end
    for t=2620,3120,100 do
      at(t,function() log("move",table.concat({ram(0x8758),ram(0xD3B0),ram(0x85C8)}," ")) end)
    end
    message(2820,"blocked") message(3050,"free")
  elseif kind==2 then
    message(2530,"spring")
  elseif kind==4 then
    at(2460,function() log("power",ram(0x893D)) end)
    message(2600,"arrow") press(2710,"a") message(2820,"damage")
    at(2830,function() log("power",ram(0x893D)) end)
  elseif kind==5 then
    message(2600,"rust") at(2700,inventory)
  elseif kind==6 then
    message(2530,"gas")
    -- Both lines scroll continuously. Compare all 27 rows of text.
    shot(2568,"asleep",15,180,225,37,27)
    message(2600,"lost_turn") message(2680,"awake")
    for _,t in ipairs({2520,2750}) do
      at(t,function() log("sleep",ram(0x86F4).." "..ram(0xD3B0)) end)
    end
  elseif kind==7 then
    message(2600,"damage") press(2710,"a") message(2820,"toasted")
    at(2900,inventory)
  elseif kind==8 then
    message(2600,"trip") at(2660,inventory)
    press(2740,"right") message(2830,"pickup") at(2910,inventory)
  elseif kind==9 then
    at(2510,monsters) message(2600,"alarm")
  else
    message(2498,"surrounded") at(2510,monsters) message(2680,"attack")
  end
  at(3150,location)
  return 3200
end
