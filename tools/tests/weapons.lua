-- Private 1F trials. Equip through the menu and attack the adjacent monster.
return function(phase, press, shot, hook, ram, log, fail, now)
  local actor, spawned = 16, false
  local function set(addr, value) emu.write(addr,value,emu.memType.snesWorkRam) end
  local family, rank, trial = phase:match("^weapon_(%d+)_(%d)_([%w_]+)$")
  family, rank = tonumber(family), tonumber(rank)
  local blast = trial == "blast"
  -- Specify slots in order. Rolls always follow the game's check order.
  local slots, rolls, mode = trial:match("^status_([SDN]+)_([%d_]+)_([a-z]+)$")
  local vision = trial:match("^vision_")
  local bind = trial:match("^bind_")
  if vision then
    slots, rolls, mode = trial:match("^vision_([BM]+)_([%d_]+)_([a-z]+)$")
    assert(slots)
  elseif bind then
    slots, rolls, mode = trial:match("^bind_([ELN]+)_([%d_]+)_([a-z]+)$")
    assert(slots)
  end
  local first = (bind and 0x8781 or vision and 0x86A5 or 0x86E1) + actor
  local second = (bind and 0x876D or vision and 0x86CD or 0x86B9) + actor
  local bracer = mode and (mode:match("^alert") and 173 or mode:match("^clear") and 160
                           or mode:match("^bless") and 155)
  local swing = bracer and 2760 or 2170
  local coins = ({empty=0,penny=1,short=99,exact=100,partial=199,full=1000,
                  high=65536,low=99,paid=100,poor=99})[trial] or 200
  local seals = ({toss={24},two={24,24},three={24,24,24},four={24,24,24,24},
                  blast={3,19,20},
                  five={24,24,24,24,24},low={35},paid={35},repeatpay={35,35},
                  both={35,24},reverse={24,35},poor={35,24}})[trial]
  -- Mixed trials encode the Katana's slots in order, e.g. mix_2_24_26.
  if trial:match("^mix_") then
    seals = {}
    for seal in trial:gmatch("_(%d+)") do seals[#seals+1] = tonumber(seal) end
    assert(#seals > 0 and #seals <= 5)
  end
  if slots then
    seals = {}
    local codes = {S=28,D=29,B=30,M=31,E=33,L=34}
    for letter in slots:gmatch("[SDBMEL]") do seals[#seals+1] = codes[letter] end
    assert(#seals <= 8)
    local values = {}
    for n in rolls:gmatch("%d+") do values[#values+1] = tonumber(n) end
    for i=1,2 do
      local pc = (bind and 0x4A72C0 or vision and 0x4A7200 or 0x4A7180) + (i-1)*64
      hook(pc+4,function()
        log("limit",table.concat({i,emu.getState()["cpu.a"] & 255}," "))
      end)
      hook(pc+14,function()
        -- Replace just the five low bits after the native RNG call.
        local n = values[i+(now() >= swing+390 and 2 or 0)]
        assert(n and n < 32)
        set(0xB6,(ram(0xB6) & 0xE0) | n)
        log("chance",table.concat({i,ram(0),ram(0xB6) & 31}," "))
      end)
      hook(pc+(bind and 44 or 46),function()
        log(bind and "flags" or "timers",ram(first).." "..ram(second))
      end)
    end
  end
  local item = bracer and 5 or (trial == "plain" or seals) and 3 or 214
  local function balance() return ram(0x893F)+256*ram(0x8940)+65536*ram(0x8941) end
  hook(0xC200E1,function()
    if now() >= 1500 or ram(0) ~= 34 or ram(1) ~= 14 or ram(3) ~= 57 then return end
    if spawned or ram(4) ~= 1 then return fail("unexpected Kid Tengu spawn") end
    spawned = true
    set(0,21) set(1,17) set(3,family) set(4,rank)
  end)
  hook(0xC30295,function()
    if now() < 1500 and ram(0) == 175 then set(0,item) set(1,6) set(2,0) end
    if now() < 1500 and bracer and ram(0) == 97 then set(0,bracer) set(1,0) set(2,0) end
  end)
  hook(0xC228B8,function()
    if now() < swing then return end
    local limit = ram(1)
    if slots and (emu.getState()["cpu.x"] & 255) ~= actor then return end
    set(0,(trial == "miss" or mode == "miss") and now() < 2360 and limit or limit-1)
    log("roll",table.concat({emu.getState()["cpu.x"] & 255,limit,ram(0)}," "))
  end)
  -- Damage before payment, after payment, after family bonuses and
  -- on entry to the final damage handler. Keep every rounding step.
  for _,site in ipairs({{0x47F178,"base"},{0x47F184,"paid"},
                         {0x4E603E,"factor"},{0x4E60A0,"boosted"}}) do
    hook(site[1],function() log(site[2],emu.getState()["cpu.a"] & 255) end)
  end
  hook(0x4E68E0,function() log("purchase",balance()) end)
  hook(0x4A4680,function() log("damage",ram(0).." "..ram(2)) end)
  local previous, condition
  emu.addEventCallback(function()
    local t = now()
    if t < 1602 then return end
    if t == 1602 then
      local origin, dest = 0x945F+34+64*14, 0x945F+21+64*17
      if not spawned or ram(origin) ~= actor or ram(dest) ~= 128
         or ram(0x85B5+actor) ~= 21 or ram(0x85C9+actor) ~= 17
         or ram(0x85C8) ~= 20 or ram(0x85DC) ~= 17 or ram(0x85F0) ~= 0 then
        return fail("unexpected combat positions")
      end
      set(origin,128) set(dest,actor)
      local s = ram(0x894F)
      if s >= 128 then return fail("missing starting weapon") end
      if bracer then
        local floor = 0x9EDF+20+64*16
        if ram(floor) ~= 125 or ram(0x8B8C+125) ~= bracer or ram(0x8950) ~= 255 then
          return fail("unexpected bracer")
        end
        emu.write(0xB16800+bracer,1,emu.memType.snesMemory)
        set(floor,128) set(0x8950,125)
      end
      if seals and #seals > 0 then
        set(0x8C0C+s,slots and 0x28 or (ram(0x8C0C+s) | 0x20))
        for i,v in ipairs(seals) do set(0x8F0C+s+128*(i-1),v) end
      end
      for i=0,2 do set(0x893F+i,(coins >> (8*i)) & 255) end
      for i=0,18 do set(0x86E1+i,100) end
      -- Raise Power and target HP to keep rounding visible on two hits.
      set(0x893D,30) set(0x893E,30)
      if bind and mode == "watch" then set(0x8604,100) set(0x8618,100) end
      local hp = not slots and seals and #seals >= 4 and 250 or 200
      -- One blow crosses half HP. Let the engine handle stopping and exploding.
      set(0x85F1+actor,blast and 80 or hp) set(0x8605+actor,blast and 120 or hp)
    end
    if t == swing-50 then
      if bracer then
        log("pair",table.concat({ram(0x8972),ram(0x8B8C+125),ram(0x89A5) & 0xF0}," "))
      end
      if slots then
        -- Clear the setup sleep and natural paralysis before the first swing.
        set(0x86E1+actor,0)
        if bind then
          if mode == "fast" then set(second,2) end
          if mode == "slow" then set(second,0) end
        else
          set(first,mode == "long" and (vision and 22 or 8) or mode == "short" and 3 or 0)
          set(second,mode == "long" and 16 or mode == "short" and 5 or 0)
          if mode == "fixed" then set(second,0xFF) end
        end
        set(0x8731+actor,0)
      end
      local s = ram(0x8970)
      if s >= 128 then return fail("weapon not equipped") end
      log("gear",table.concat({s,ram(0x8B8C+s),ram(0x8C8C+s),ram(0x85A1+actor),
                               ram(0x8619+actor),ram(0x893D)}," "))
      if seals then
        for i=1,#seals do log("seal",ram(0x8F0C+s+128*(i-1))) end
      end
    end
    if slots and t >= swing-50 then
      local timers = ram(first).." "..ram(second)
      if timers ~= condition then log("condition",timers) condition = timers end
      if bind and mode == "watch" and t >= 2550 and (t-2550)%150 == 0 then
        log("turn",table.concat({ram(first),ram(second),ram(0x8604),ram(0x86E1+17),ram(0x86E1+18)}," "))
      end
      if vision and (t == swing+140 or t == swing+320) then
        log("location",ram(0x85B5+actor).." "..ram(0x85C9+actor))
      end
    end
    local state = table.concat({ram(0x8970),ram(0x85F1+actor),balance()}," ")
    if state ~= previous then log("state",state) previous = state end
    if blast and (t == 2120 or t == 2240 or t == 2700) then
      log("urchin",table.concat({ram(0x85A1+actor),ram(0x85F1+actor),ram(0x8605+actor),ram(0x8604)}," "))
    end
  end,emu.eventType.endFrame)
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  press(1640,"x") press(1770,"a") press(1860,"a") press(1950,"a")
  if family == 6 and rank == 1 then shot(2020,"equipped",15,180,225,34) end
  if bracer then
    press(2130,"x") press(2230,"a") press(2300,"down") press(2390,"a") press(2500,"a")
    shot(2590,"pair",15,180,225,34)
  end
  press(swing,"a")
  -- The Mamul can counter immediately. Wait for both lines of its attack.
  if mode == "miss" or (mode and mode:match("fail$")) then
    shot(swing+120,"first",15,180,225,34)
    return swing+150
  end
  shot(swing+70,"first",15,180,225,34)
  if bind then
    press(swing+190,"a")
    -- Capture after the scroll settles and before Bowya's counterattack.
    shot(swing+236,"effect",15,180,225,34)
    if mode == "both" or (mode == "watch" and slots == "EL") then
      press(swing+300,"a") shot(swing+365,"continued",15,180,225,34)
    end
    if mode == "watch" then
      for t=2570,4220,150 do press(t,"wait",1) end
      return 4380
    end
    return swing+380
  end
  if slots then
    press(swing+190,"a") shot(swing+280,"effect",15,180,225,34)
    if mode == "again" or mode == "fade" then
      press(2560,"a") shot(2650,"second",15,180,225,34)
      if mode == "again" then
        press(2760,"a") shot(2850,"repeat",15,180,225,34)
      end
      return 2910
    elseif mode == "expire" then
      for t=2560,vision and 4810 or 3910,150 do press(t,"wait",5) end
      return vision and 4950 or 4050
    end
    return swing+330
  end
  press(2360,"a") shot(2450,"second",15,180,225,34)
  if blast then
    press(2580,"a") -- advance from the sword hit to Shiren's blast damage
    shot(2700,"blast",15,180,225,34)
    return 2730
  end
  return 2480
end
