-- Time Bomb through Introduction Letter. Each replay gets a private journal.
return function(phase,press,shot,hook,ram,log,fail,now)
  local kind=assert(({bomb=111,haven=112,gather=113,wake=114,rice=115,back=116,
                      foe=118,item=119,aura=120,letter=121,readbomb=111,readhaven=112,
                      control=118,loose=121,stored=121,cursed=121,written=104})[phase])
  local place=phase=="bomb" or phase=="haven" or phase=="control"
  local shop=phase=="loose" or phase=="stored" or phase=="cursed" or phase=="written"
  local other=phase=="rice" and 3 or shop and 180 or 175
  local function mem(a) return emu.read(a,emu.memType.snesMemory) end
  local start=20+64*17
  local function set(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
  local function at(t,fn)
    emu.addEventCallback(function() if now()==t then fn() end end,emu.eventType.endFrame)
  end
  local function record(key,...) log(key,table.concat({...}," ")) end
  local function message(t,name) shot(t,name,15,180,225,34) end
  hook(0xC30295,function()
    if now()>=1590 then return end
    if ram(0)==175 then set(0,kind) set(1,0) set(2,0)
    elseif ram(0)==97 then set(0,other) set(1,0) set(2,0) end
  end)
  hook(0x4A4680,function() record("damage",ram(0),ram(2)) end)
  local function setup()
    local tile=0x9EDF+start
    if ram(0x85C8)~=20 or ram(0x85DC)~=17 or ram(0xD5EE)~=10 or ram(0xD5F2)~=1
       or ram(0x894F)~=119 or ram(0x8950)~=255 or ram(tile-64)~=125 or ram(tile)~=128
       or ram(0x8B8C+119)~=kind or ram(0x8B8C+125)~=other then return fail("unexpected fixture") end
    set(tile-64,128) set(0x8950,125)
    for _,i in ipairs({kind,other}) do emu.write(0xB16800+i,1,emu.memType.snesMemory) end
    -- Contrast the natural light sleepers with one timed sleep effect.
    if phase=="wake" then set(0x86E1+12,140)
    else for i=0,18 do set(0x86E1+i,140) end end
    -- These two scrolls stick only after pickup. Walk onto them normally.
    if place then set(tile-64,119) set(0x894F,255) set(0x8950,255) end
    if phase=="haven" or phase=="control" then
      local src=0x945F+ram(0x85C0)+64*ram(0x85D4)
      if ram(src)~=11 or ram(0x945F+start+1)~=128 then return fail("missing Mamul") end
      set(src,128) set(0x945F+start+1,11) set(0x85C0,21) set(0x85D4,17) set(0x87C8,1)
      set(0x873C,0)
    end
    if shop then
      -- Same route, floor and RNG for all four bag configurations.
      set(0xD5EE,4) set(0xD5EC,9) set(0xD5F2,9) set(0xD5FE,9)
      set(tile-64,0x83) set(0xB6,5)
      set(0x8C8C+125,4)
      if phase=="stored" then
        set(0x894F,125) set(0x8950,255) set(0x8E0C+125,119) set(0x8C8C+125,3)
      elseif phase=="cursed" then set(0x8C0C+119,0x40)
      elseif phase=="written" then
        -- Same six spelling arrays as spells.lua. A written scroll retains type $68.
        for i,a in ipairs({0x8C8C,0x8D0C,0x8F0C,0x8F8C,0x8C0C,0x8D8C}) do
          set(a+119,string.byte("LETTER",i)-string.byte("A")+20)
        end
      end
    end
    if phase=="aura" then for i=10,18 do set(0xD420+i,128) end end
  end
  at(1602,setup)
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  local function bag()
    record("bag",ram(0x894F),ram(0x8950),ram(0x8B8C+119),ram(0x8B8C+125))
  end
  if shop then
    local function inventory()
      bag()
      record("stock",ram(0xD5EE),ram(0xD5F2),ram(0x8C0C+119),ram(0x8E0C+125),ram(0xC174))
      if phase=="written" then
        record("spelling",ram(0x8C8C+119),ram(0x8D0C+119),ram(0x8F0C+119),
               ram(0x8F8C+119),ram(0x8C0C+119),ram(0x8D8C+119))
      end
    end
    at(1620,inventory)
    press(1640,"up") press(1820,"a")
    -- The first check controls shop selection. The second is for shop stock.
    hook(0x47D800,function() if now()>1602 then log("roll",ram(0)) end end)
    hook(0x47D817,function() log("override",1) end)
    hook(0x47D81E,function() log("override",0) end)
    hook(0xC393C9,function() log("eligible",ram(0xBE8E)) end)
    hook(0xC35684,function() log("letter",mem(0xB57E2F)) end)
    at(2270,inventory)
    return 2300
  end
  if place then
    local function ground()
      record("ground",ram(0xD3B0),ram(0x8D8C+119),ram(0x9EDF+start),mem(0xB57E34),
             ram(0x8604),ram(0x8B8C+125))
    end
    at(1620,ground)
    press(1640,"up") message(1750,"pickup") press(1780,"down")
    at(1900,function()
      set(0x8950,125)
      if phase~="bomb" then
        if ram(0x945F+start+1)~=11 then return fail("Mamul left before placement") end
        set(0x86EC,0)
      end
      bag() ground()
    end)
    press(1950,"x") press(2070,"a") press(2170,"a")
    shot(2230,"menu",23,46,166,32)
    press(2270,"down") press(2360,"down") press(2450,"a")
    at(2456,ground) at(2590,ground)
    if phase=="bomb" then
      for _,t in ipairs({2650,2810,2970,3130}) do press(t,"a") end
      for _,t in ipairs({2760,2910,3090,3270}) do at(t,ground) end
      message(3270,"blast") at(3300,bag)
      return 3380
    end
    if phase=="control" then message(2590,"hit") end
    at(2630,function()
      bag()
      record("adjacent",ram(0x85C8),ram(0x85DC),ram(0x945F+start+1),ram(0x86EC))
    end)
    return 2700
  end

  at(1620,bag)
  press(1640,"x") press(1770,"a") press(1860,"a") press(1950,"a")
  shot(1910,"menu",23,46,166,32)
  at(2220,bag)
  if phase=="gather" then
    local function room()
      local total,near=0,0
      for p=0,2687 do
        if ram(0x945F+p)<19 then
          total=total+1
          if math.abs(p%64-20)<=1 and math.abs(p//64-17)<=1 then near=near+1 end
        end
      end
      record("monsters",total,near,ram(0x8604))
    end
    at(1620,room) at(1956,room) at(2210,room)
    message(2050,"summon") message(2210,"attack")
    return 2300
  elseif phase=="back" then
    local function location() record("location",ram(0xD5F9),ram(0x85C8),ram(0x85DC)) end
    at(1620,location) message(2040,"read")
    shot(2910,"score",19,182,216,33) press(2950,"a")
    at(3270,function() location() bag() end)
    return 3350
  elseif phase=="foe" or phase=="item" or phase=="aura" then
    local function flags()
      record("flags",ram(0xD5F2),ram(0xBE60),ram(0xBE61),mem(0xB17F3B))
      if phase=="aura" and ram(0xD5F2)==1 then
        local active=0
        for i=10,18 do if ram(0xD420+i)~=0 then active=active+1 end end
        log("auras",active)
      end
    end
    at(1620,flags) at(2210,flags) message(2110,"result")
    at(2320,function() set(0x9EDF+start-64,0x83) end)
    press(2390,"up") press(2570,"a") at(3250,flags)
    return 3310
  elseif phase=="wake" then
    local function sleep()
      for i=10,18 do record("sleep",i,ram(0x8731+i),ram(0x86E1+i)) end
    end
    at(1620,sleep) at(1956,sleep)
  elseif phase=="rice" then
    press(2070,"down") shot(2140,"choose",20,40,210,36) press(2160,"a")
  end
  message(2300,"read") press(2380,"a") message(2440,"result")
  return 2520
end
