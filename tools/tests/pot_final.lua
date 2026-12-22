-- Final nine pots on private copies of the Impasse Valley 1F journal.
return function(phase,press,shot,hook,ram,log,fail,now)
  local kind=assert(({
    gaibara=194,silly=195,tough=196,stress=197,bless=199,blessblank=199,
    curse=200,curseblank=200,purify=200,bracer=200,heal=201,full=201,
    dry=202,refill=202,trap=202,sword=202,boost=202,store=203,loot=203,swarm=203
  })[phase])
  local target=({blessblank=104,curseblank=104,purify=86,bracer=155})[phase] or 3
  local family=({sword=2,boost=3})[phase]
  local toss=phase=="loot" or phase=="swarm"
  local function set(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
  local function at(t,fn)
    emu.addEventCallback(function() if now()==t then fn() end end,emu.eventType.endFrame)
  end
  local function record(key,...) log(key,table.concat({...}," ")) end
  local function message(t,name) shot(t,name,15,180,225,34) end
  local front=21+64*17
  local tile=0x9EDF+front
  local function inventory()
    record("bag",ram(0x894F),ram(0x8950),ram(0x8B8C+119),ram(0x8C8C+119),ram(0x8E0C+119))
    record("item",ram(0x8B8C+125),ram(0x8C0C+125),ram(0x8C8C+125),ram(0x8F0C+125))
    log("hp",ram(0x8604))
  end
  local function water()
    record("water",ram(0xD5EE),ram(0xA95F+front),ram(tile),ram(0x8D0C+119))
    if family then record("stats",ram(0x85A1+16),ram(0x85F1+16),ram(0x867D+16)) end
  end
  hook(0xC30295,function()
    if now()<1590 then
      if ram(0)==175 then set(0,kind) set(1,4) set(2,0)
      elseif ram(0)==97 then set(0,target) set(1,target==3 and 3 or 0) set(2,0) end
    elseif toss then log("drop",ram(0)) end
  end)
  hook(0xC200E1,function()
    if now()<1500 and family and ram(0)==34 and ram(1)==14 and ram(3)==57 then
      set(3,family)
    elseif now()>1602 and toss then record("spawn",ram(0),ram(1),ram(3),ram(4)) end
  end)
  if toss then
    -- Keep the seed's no-monster roll for loot. Select the other branch for swarm.
    hook(0x4A619A,function()
      if phase=="swarm" then set(0xB6,1) end
      log("roll",ram(0xB6)&3)
    end)
  end
  if kind<=197 then
    hook(0xC331AF,function() log("bounce",ram(0)) end)
  end
  at(1602,function()
    local src=0x9EDF+20+64*16
    if ram(0x85C8)~=20 or ram(0x85DC)~=17 or ram(0xD5EE)~=10 or ram(0xD5F2)~=1
       or ram(0x894F)~=119 or ram(0x8950)~=255 or ram(0x8B8C+119)~=kind
       or ram(src)~=125 or ram(0x8B8C+125)~=target or ram(tile)~=128
       or ram(0x945F+front)~=128 then return fail("unexpected starting floor") end
    set(src,128) set(0x8950,125)
    set(0x8D8C+125,1)
    if target==3 then
      set(0x8C0C+125,({bless=0x68,curse=0xA8})[phase] or 0x28)
      set(0x8F0C+125,28)
    else set(0x8C0C+125,0) end
    emu.write(0xB16800+kind,1,emu.memType.snesMemory)
    if phase=="bracer" then emu.write(0xB16800+target,1,emu.memType.snesMemory) end
    for i=0,18 do set(0x86E1+i,140) end
    if kind<=197 or toss then set(0xA95F+front+1,0xF0) end
    if phase=="heal" then set(0x8604,2) end
    if kind==202 then
      if family or phase=="trap" then
        set(0x8D0C+119,4)
      else
        set(0xA95F+front,0xB0)
        if phase=="refill" then set(0xD5EE,21) end -- use Match Cave's route ID
      end
      if phase=="trap" then set(tile,0xCC) end
      if family then
        local old=0x945F+34+64*14
        if ram(old)~=16 or ram(0x85A1+16)~=family then return fail("missing target") end
        set(old,128) set(0x945F+front,16)
        set(0x85B5+16,21) set(0x85C9+16,17) set(0x87BD+16,1) set(0x85F1+16,2)
      end
      water()
    end
    inventory()
  end)
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  press(1640,"x") press(1770,"a") press(1860,"a") press(1950,"down")
  shot(1990,"menu",23,46,166,32)
  if toss then
    press(2020,"down") press(2100,"a")
    message(2160,"break")
    if phase=="swarm" then message(2350,"attack") end
    at(2400,function()
      inventory()
      for p=0,64*42-1 do
        local slot=ram(0x9EDF+p)
        if slot<119 then record("floor",p%64,p//64,ram(0x8B8C+slot)) end
      end
    end)
    return 2450
  end
  press(2020,"a")
  if kind==202 then
    at(2030,water) at(2270,water) at(2280,inventory)
    message(2140,"water")
    if phase=="trap" then press(2350,"a") message(2440,"broken") end
    if phase=="refill" or phase=="dry" then
      press(2310,"x") press(2430,"a")
      shot(2530,"remaining",23,46,166,16)
      return 2580
    end
    return 2490
  end
  press(2100,"down") press(2200,"a")
  message(2240,"insert")
  at(2340,inventory)
  if phase=="store" then return 2400 end
  if phase=="heal" then
    press(2400,"a") message(2440,"restored") press(2680,"a")
  else press(2500,"a") end
  shot(phase=="heal" and 2750 or 2560,"inside",24,46,153,16)
  if kind>197 then return 2800 end
  press(2660,"b") press(2720,"a") press(2780,"down") press(2860,"down")
  shot(2920,"toss",199,45,45,82)
  press(2960,"a")
  if phase~="tough" then message(3050,"break") end
  at(3250,function()
    inventory()
    record("landing",ram(tile),ram(0xA95F+front+1))
  end)
  return 3300
end
