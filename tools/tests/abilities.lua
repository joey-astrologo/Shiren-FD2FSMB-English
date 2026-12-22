-- Private 1F encounters. Let the game choose attacks and format messages.
return function(phase, press, shot, hook, ram, log, fail, now)
  -- Family, level, starting item type, amount and optional second item.
  local encounters = {
    gaze={38,1,23,2,87}, gaze_chain={38,1,23,2,87},
    gaze_herb={38,1,23,2,61}, gaze_staff={38,1,23,2,124},
    echo={38,1,31,2,87}, super_echo={38,2,31,2,87}, hyper_echo={38,3,31,2,87},
    ultra_echo={38,4,31,2,87}, echo_seal={38,1,23,2,87},
    clarity={38,1,160,0,87}, both={38,1,160,0,31}, calm={17,4,160},
    herb_hit={17,1,152}, antidote={17,1,24}, drainproof={17,1,172}, poison_drop={17,1,170},
    dizzy={17,2,152}, clear_mind={17,2,160}, misfire={17,2,170}, confusion_drop={17,2,152},
    sleepy={17,3,152}, alert={17,3,173}, sleep_drop={17,3,152},
    frenzy={17,4,152}, seed_drop={17,4,152},
    theft={10,1,23}, guarded={10,1,36}, gitan={5,1,87},
    rice={35,2,87}, weed={45,3,87}, pot={45,2,180,4},
    curse={36,1,23,2}, purify={36,1,23,2,86}, bless={36,1,155,0,23},
    rust={9,1,23,2}, leather={9,1,22,2}, coat={9,1,152,0,23},
    chrome={9,1,23,2,108}, strip={9,3,23,2,108},
    disarm={19,1,23,2}, stuck={19,1,23,2},
    no_grip={19,1,152,0,23}, grip={19,1,162,0,23}, grip_seal={19,1,152,0,23},
    katana={19,2,3,2}, wrist={19,3,152}, arrows={19,4,16,17}
  }
  local mage, slot, defense = phase:match("^mage_(%d)(%d)_(%a+)$")
  if mage then
    slot = tonumber(slot)
    encounters[phase] = {37,tonumber(mage),defense == "echo" and 31 or 23,2}
  end
  local hermit, trial = phase:match("^hermit_(%d)_(%a+)$")
  if hermit then
    local remedy = {medical=40, herb=72, peach=75}
    local equipment = trial == "echo" and 31 or trial == "bracer" and 151 or 23
    encounters[phase] = {7,tonumber(hermit),equipment,equipment == 151 and 0 or 2,remedy[trial]}
  end
  local foe, rank, protection = phase:match("^(%a+)_(%d)_(%a+)$")
  local attack, levelText, slots, firstRoll, secondRoll, page =
    phase:match("^ward_(%a+)_(%d)_([SDBMEL]+)_(%d+)_(%d+)_([a-z]+)$")
  local watch = page == "watch" or page == "watchboth"
  local continued = page == "both" or page == "watchboth"
  if attack then
    foe = (attack == "melee" or attack == "diagonal") and "rock" or attack
    local closeShot = (attack == "bowya" or attack == "kid") and (page == "near" or watch or continued)
    rank, protection = levelText, closeShot and "near" or "ward"
  end
  local bandit, choice, defenseType = phase:match("^bandit_(%d)(%d)_(%a+)$")
  local tank = foe == "tank"
  local archer = foe == "bowya" or foe == "kid"
  local arrows = bandit or archer
  local rock = foe == "rock"
  local stacks = rock and ({one=1,two=2,three=3,four=4})[protection]
  local adjacent = rock and (protection == "adjacent" or stacks or attack == "melee" or attack == "diagonal")
  local coins = rock and ({empty=0,penny=1,short=99,exact=100,full=1000,high=65536,
                           paid=100,low=99})[protection]
  local fire = foe == "dragon" or foe == "priest" or tank or arrows or rock
  local pair = fire and protection == "pair"
  if rock then
    local equipment = ({counter=29,adjacent=29,reflex=32,miss=170,berserk=168,
                        bracer=152,misfire=152,paid=23,low=23})[protection]
    encounters[phase] = {6,tonumber(rank),equipment or (coins and 39 or 23),2}
  elseif arrows then
    if bandit then protection = defenseType end
    local equipment = ({anti=24,proof=172,miss=170,shield=35})[protection] or 23
    local second = ({control=152,combo=170,double=170})[protection]
    pair = second ~= nil
    encounters[phase] = {bandit and 56 or foe == "bowya" and 4 or 46,
                         tonumber(bandit or rank),equipment,2,second}
  elseif fire then
    local equipment = (pair or protection == "shield") and (tank and 35 or 27) or 23
    local weapon = pair and (tank and 3 or 4) or nil
    encounters[phase] = {tank and 34 or foe == "dragon" and 20 or 8,tonumber(rank),equipment,2,weapon}
  end
  local family, level, item, amount, extra = table.unpack(assert(encounters[phase]))
  local armor, daikon, gaze = family == 19, family == 17, family == 38
  local spawnX = (tank or family == 20) and 18 or daikon and (level == 1 and 18 or 15) or 21
  if arrows then spawnX = protection == "far" and 14 or protection == "near" and 19 or 15 end
  if slots and page == "gap" then spawnX = 18 end
  if rock then spawnX = adjacent and 19 or 20-2*level-(protection == "far" and 1 or 0) end
  local gear, bracer = family == 36 or family == 9 or armor, extra == 23
  local shield, money = family == 10, phase == "gitan"
  local actor, spawned = 16, false
  local function set(addr, value) emu.write(addr, value, emu.memType.snesWorkRam) end
  if slots then
    local rolls = {tonumber(firstRoll),tonumber(secondRoll)}
    local codes = {S=23,D=24,B=25,M=26,E=28,L=29}
    local vision = slots:match("^[BM]+$")
    local bind = slots:match("^[EL]+$")
    assert(bind or vision or slots:match("^[SD]+$"))
    local first = (bind and 0x8781 or vision and 0x86A5 or 0x86E1) + actor
    local second = (bind and 0x876D or vision and 0x86CD or 0x86B9) + actor
    local shieldSlot = family == 20 and 118 or 119
    -- Override only the low five bits following each native status roll.
    for i=1,2 do
      local pc = (bind and 0x4F4C40 or vision and 0x4F4B80 or 0x4F4B00)+(i-1)*64
      hook(pc+4,function() log("limit",i.." "..(emu.getState()["cpu.a"] & 255)) end)
      hook(pc+14,function()
        -- The follow-up attack should show the existing effect without reapplying it.
        local roll = watch and now() >= 2550 and 31 or rolls[i]
        set(0xB6,(ram(0xB6) & 0xE0) | roll)
        log("chance",table.concat({i,ram(0),ram(0xB6) & 31}," "))
      end)
      hook(pc+(bind and 44 or 46),function()
        log(bind and "flags" or "timers",ram(first).." "..ram(second))
      end)
    end
    if bind then hook(0x4F4C79,function() log("target",ram(0x871D+actor)) end) end
    hook(0x4F4A10,function() log("distance",ram(0)) end)
    emu.addEventCallback(function()
      local t = now()
      if t == 1620 then
        local s = ram(0x894F)
        if s ~= shieldSlot or ram(0x8B8C+s) ~= 23 or #slots > 8 then return fail("bad shield") end
        set(0x8C0C+s,0x28)
        for i=1,#slots do set(0x8F0C+s+128*(i-1),codes[slots:sub(i,i)]) end
        if attack == "diagonal" then
          local tile = 0x945F+spawnX+64*17
          if ram(tile-64) ~= 128 then return fail("occupied diagonal") end
          set(tile,128) set(tile-64,actor) set(0x85C9+actor,16)
        end
      elseif t == 1970 then
        local s = ram(0x8971)
        if s ~= shieldSlot then return fail("shield not equipped") end
        for i=1,#slots do log("seal",ram(0x8F0C+s+128*(i-1))) end
      end
      if t == 1970 or t == 2120 or t == 2310 or t == 2500 or (page == "retreat" and t == 2730) then
        log("status",table.concat({ram(0x8604),ram(0x85F1+actor),ram(first),
                                   ram(second),ram(0x85B5+actor),ram(0x85C9+actor)}," "))
      end
      if watch and (t == 2550 or t == 2720 or t == 2890) then
        log("turn",table.concat({ram(first),ram(second),ram(0x8604),ram(0x86E1+17),
                                 ram(0x85B5+actor),ram(0x85C9+actor)}," "))
      end
    end,emu.eventType.endFrame)
  end
  hook(0xC200E1, function()
    if now() >= 1500 or ram(0) ~= 34 or ram(1) ~= 14 or ram(3) ~= 57 then return end
    if spawned or ram(4) ~= 1 then return fail("unexpected Kid Tengu spawn") end
    spawned = true
    set(0,spawnX)
    set(1,17)
    set(3,family)
    set(4,level)
  end)
  hook(0xC30295, function()
    if now() >= 1500 then return end
    local kind = ram(0)
    if kind == 175 then
      set(0,item)
      set(1,amount or 0)
    elseif shield and kind == 25 then
      set(0,87)
      set(1,0)
    elseif extra and kind == 97 then
      set(0,extra)
      set(1,phase == "gaze_staff" and 4 or bracer and 2 or 0)
    else return end
    set(2, 0)
  end)
  emu.addEventCallback(function()
    if now() ~= 1602 then return end
    -- The map still records the tile chosen before the constructor ran.
    local origin, dest = 0x945F+34+64*14, 0x945F+spawnX+64*17
    if not spawned or ram(origin) ~= actor or ram(dest) ~= 128
       or ram(0x85A1+actor) ~= family or ram(0x8619+actor) ~= level
       or ram(0x85B5+actor) ~= spawnX or ram(0x85C9+actor) ~= 17
       or ram(0x85C8) ~= 20 or ram(0x85DC) ~= 17 then return fail("bad encounter") end
    set(origin,128)
    set(dest,actor)
    if phase == "stuck" then
      set(0x8C0C+119,ram(0x8C0C+119) | 0x40)
    elseif phase == "grip_seal" then
      -- Fused Rustproof Bracer with Grip in the second slot.
      set(0x8C0C+119,ram(0x8C0C+119) | 0x20)
      set(0x8F8C+119,34)
    end
    if phase == "echo_seal" then
      set(0x8C0C+119,ram(0x8C0C+119) | 0x20)
      set(0x8F0C+119,7)
    end
    if gaze or daikon or mage or hermit or fire then set(0x8731+actor,0) end
    if pair then set(0x86E1+actor,100) end -- sleep through the first equip
    if (arrows or rock) and (pair or item >= 150) then
      emu.write(0xB16800+(extra or item),1,emu.memType.snesMemory)
    end
    if bracer or (gaze and item == 160) or phase == "wrist" or (daikon and item ~= 24)
       or trial == "bracer" then
      emu.write(0xB16800+item,1,emu.memType.snesMemory)
    end
    if shield or extra then
      -- Move one generated floor item into the second bag slot.
      local floor = 0x9EDF+(shield and 16+64*24 or 20+64*16)
      local second = family == 20 and 124 or 125 -- the Dragon also carries an item
      if ram(floor) ~= second or ram(0x8B8C+second) ~= (extra or 87) or ram(0x8950) ~= 255 then
        return fail("unexpected second item")
      end
      if phase == "gaze_staff" and ram(0x8C8C+125) ~= 4 then
        return fail("expected four staff charges")
      end
      set(floor,128)
      set(0x8950,second)
    elseif money then
      set(0x8731+actor,0) -- Start Gamara awake.
      set(0x893F,232)
      set(0x8940,3) -- 1,000 Gitan
    end
  end, emu.eventType.endFrame)

  if armor then
    hook(0xC21C78, function()
      -- For higher levels supply a special attack roll before CMP #$40.
      -- Leave the equipment selection, direction and landing to the game.
      if level > 1 then set(0,0x3F) end
      log("roll",ram(0))
    end)
    hook(0xC21CA0, function() log("disarm",emu.getState()["cpu.a"] & 255) end)
  end
  local function snapshot(t)
    emu.addEventCallback(function()
      if now() ~= t then return end
      local x,y = ram(0x85B5+actor),ram(0x85C9+actor)
      if ram(0x945F+x+64*y) ~= actor then return fail("monster missing from map") end
      local first, second, held = ram(0x894F), ram(0x8950), ram(0x8759+actor)
      local function kind(slot) return slot < 128 and ram(0x8B8C+slot) or 255 end
      if gear then
        -- Bag order, type, flags, signed upgrade, identification and first two seals.
        local data = {}
        for _,s in ipairs({first,second}) do
          data[#data+1] = s
          if s < 128 then
            local plus = ram(0x8C8C+s)
            for _,v in ipairs({kind(s),ram(0x8C0C+s),plus < 128 and plus or plus-256,
                               ram(0x8D8C+s),ram(0x8F0C+s),ram(0x8F8C+s)}) do
              data[#data+1] = v
            end
          end
        end
        log("gear",table.concat(data," "))
        if armor then
          -- The same slot must be in the bag or on the floor, even after
          -- losing an equipped item. Scan the map for duplicate drops.
          local slot = bracer and 125 or 119
          local state = {ram(0x85C8),ram(0x85DC),ram(0x8970),ram(0x8971),
                         ram(0x8972),ram(0x8973)}
          for i=0,2687 do
            if ram(0x9EDF+i) == slot then
              state[#state+1] = i%64
              state[#state+1] = i//64
              log("floor",table.concat({kind(slot), ram(0x8C0C+slot), ram(0x8C8C+slot),
                                        ram(0x8D8C+slot), ram(0x8F0C+slot), ram(0x8F8C+slot)}, " "))
            end
          end
          log("location",table.concat(state," "))
        end
        return
      end
      log("inventory", table.concat({first,kind(first),second,kind(second),held,kind(held)}, " "))
      if shield or money then log("monster", x.." "..y) end
      if money then
        log("balance",ram(0x893F)+256*ram(0x8940)+65536*ram(0x8941))
        if held < 128 then
          log("purse",ram(0x8C8C+held)+256*ram(0x8D0C+held))
        end
      elseif phase == "pot" then
        local data = {ram(0x8C8C+first)}
        local slot = ram(0x8E0C+first)
        while slot ~= 255 do
          if slot >= 128 or #data > 7 then return fail("invalid pot chain") end
          data[#data+1] = slot
          data[#data+1] = kind(slot)
          slot = ram(0x8E0C+slot)
        end
        log("contents", table.concat(data," "))
      end
    end, emu.eventType.endFrame)
  end
  local function message(t,name) shot(t,name,15,180,225,34) end
  local function bag(t,name,rows) shot(t,name,25,46,152,16*rows) end
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  snapshot(1620)
  if shield or gear or daikon or gaze or mage or hermit or fire then
    press(1640,"x")
    press(1770,"a")
    if not mage and not hermit and not fire then bag(1830,"before",(shield or extra) and 2 or 1) end
    press(1860,"a")
    press(1950,"a")
    -- Capture between the equip message at 1953 and the cast at 1974.
    if not mage and not hermit and not fire and (not gaze or level == 1) then
      message(gaze and 1970 or phase == "poison_drop" and 1982 or 2010,"equipped")
    end
  end
  if rock then
    -- Keep the native range table and the adjacent melee fallback. Test
    -- the last throw roll and the first roll that skips a throw.
    hook(0xC26AE9,function()
      if now() < 1950 or (emu.getState()["cpu.y"] & 255) ~= actor then return end
      local limit = level == 1 and 96 or 64
      set(0,protection == "skip" and limit or limit-1)
      log("aim",ram(0))
    end)
    hook(0xC26B05,function() log("range",(emu.getState()["cpu.a"] & 255).." "..ram(0)) end)
    hook(0xC21E15,function()
      log("arc",table.concat({ram(1),ram(4),ram(5),ram(6),ram(7)}," "))
    end)
    hook(0x4E4680,function() log("rock",table.concat({ram(0),ram(1),ram(2)}," ")) end)
    -- Misfire bypasses both the roll and the physical damage routine.
    hook(0x4E4690,function() set(0xB6,protection == "dodge" and 96 or 95) end)
    hook(0x4E4694,function() log("accuracy",emu.getState()["cpu.a"] & 255) end)
    hook(0xC228EF,function() log("physical",table.concat({ram(0),ram(1),ram(2)}," ")) end)
    hook(0x4A4680,function() log("incoming",ram(2)) end)
    hook(0x4F4780,function() log("counter",ram(0)) end)
    hook(0x47DA00,function() log("return",ram(0)) end)
    local seal = ({fused=6,evade=8,blast=10,back=42,paid=19,low=19,misfire=24})[protection]
    local previous
    emu.addEventCallback(function()
      local t = now()
      if t < 1620 then return end
      if t == 1620 then
        set(0x8604,100)
        set(0x8618,100)
        for i=0,18 do if i ~= actor then set(0x86E1+i,100) end end
        if protection == "offset" then
          -- Keep the same horizontal distance but break the straight line.
          local tile = 0x945F+spawnX+64*17
          if ram(tile-64) ~= 128 then return fail("occupied rock origin") end
          set(tile,128) set(tile-64,actor)
          set(0x85C9+actor,16)
        elseif protection == "over" then
          -- A sleeping Bean Bandit stands between the thrower and Shiren.
          local origin, dest = 0x945F+13+64*25, 0x945F+19+64*17
          if ram(origin) ~= 17 or ram(dest) ~= 128 or ram(0x85A1+17) ~= 56 then
            return fail("unexpected intervening monster")
          end
          set(origin,128) set(dest,17)
          set(0x85B5+17,19) set(0x85C9+17,17)
        end
        if coins then
          for i=0,2 do set(0x893F+i,(coins >> (8*i)) & 255) end
        end
        if seal or stacks then
          local s = ram(0x894F)
          set(0x8C0C+s,ram(0x8C0C+s) | 0x20)
          for i=1,stacks or 1 do set(0x8F0C+s+(i-1)*128,seal or 6) end
        end
      end
      local state = table.concat({ram(0x8604),ram(0x85F1+actor),ram(0x8971),ram(0x8972),
                                  ram(0x85B5+actor),ram(0x85C9+actor)}," ")
      if state ~= previous then log("health",state) previous = state end
      if t == 1970 or t == 2100 then
        log("balance",ram(0x893F)+256*ram(0x8940)+65536*ram(0x8941))
        log("floor",ram(0x9EDF+20+64*17))
        if protection == "over" then
          log("between",ram(0x945F+19+64*17).." "..ram(0x85F1+17))
        end
      end
    end,emu.eventType.endFrame)
    if adjacent then
      message(2008,"dodge")
      press(2180,"a")
      if slots then
        message(2330,"melee")
        if page == "more" or page == "retreat" or continued then
          press(2370,"a") message(2480,"effects")
          if continued then
            press(2570,"a") message(2650,"continued")
            return 2690
          end
          if page == "retreat" then
            press(2570,"wait",5)
            return 2750
          end
          return 2520
        end
        return 2350
      end
      message(2246,"melee")
      message(2310,"counter")
      return 2330
    end
    if protection ~= "skip" and protection ~= "far" then message(2130,"result") end
    return 2150
  end
  if fire then
    local seal = (tank or arrows) and 10 or 5
    local seals = ({scales={5},blast={10},back={42},both={seal,42},two={seal,seal},
                    three={seal,seal,seal},guard={seal,seal,42},finish={42},fused={4},
                    control={10,42},combo={10,42},double={10,10,42}})[protection]
    -- After the second equip use a high roll for Tanks and the first
    -- two Dragons. Higher Dragons require a low roll to breathe fire.
    if bandit then
      -- Test both sides of CMP $00. Keep the game's distance and line
      -- checks, and only select the low two bits of the projectile roll.
      hook(0x4EC617,function() log("distance",ram(0)) end)
      hook(0xC26A9F,function()
        if now() >= 1950 and (emu.getState()["cpu.x"] & 255) == actor then
          set(0,protection == "walk" and 127 or 128)
          log("aim",ram(0))
        end
      end)
      hook(0x4EC6A6,function() set(0xB6,(ram(0xB6) & 0xFC) | tonumber(choice)) end)
      hook(0x4EC6B5,function()
        local cpu = emu.getState()
        log("choice",(cpu["cpu.x"] & 255).." "..(cpu["cpu.a"] & 255))
      end)
    elseif archer then
      -- The two families use opposite comparisons to select a shot.
      hook(foe == "bowya" and 0xC26A9F or 0xC26C25,function()
        if now() < 1950 or (emu.getState()["cpu.x"] & 255) ~= actor then return end
        set(0,foe == "bowya" and 64 or 127)
        log("aim",ram(0))
      end)
      hook(0xC228B8,function()
        if now() < 1950 or now() >= 3000 then return end
        -- Keep Misfire's zero threshold. Otherwise supply the last hit
        -- or first miss roll for each actor the arrow reaches.
        local limit = ram(1)
        if limit > 0 then set(0,limit - (protection == "drop" and 0 or 1)) end
        log("accuracy",table.concat({emu.getState()["cpu.x"] & 255,limit,ram(0) & 127}," "))
      end)
    elseif pair and (tank or level <= 2) then
      hook(not tank and level == 1 and 0xC26A9F or 0xC26C44,function()
        if now() >= 2500 and (emu.getState()["cpu.x"] & 255) == actor then set(0,255) end
      end)
    elseif family == 20 and level >= 3 then
      hook(level == 3 and 0x4EABDB or 0x4EABE3,function()
        if now() >= 1950 and (emu.getState()["cpu.x"] & 255) == actor then
          set(0,level == 3 and 15 or 31)
        end
      end)
    end
    if arrows then
      hook(0xC33396,function() log("projectile",ram(0x8B8C+ram(0))) end)
      hook(0x478300,function() log("landing",ram(0x8B8C+ram(0))) end)
      hook(0x4F5080,function() log("direct",ram(0)) end)
    end
    if tank or arrows then
      -- One shell can hit multiple actors. Check the damage before and
      -- after reduction for every target, including nearby monsters.
      hook(0xC21F89,function()
        log("shell",table.concat({ram(0),ram(1),emu.getState()["cpu.a"] & 255}," "))
      end)
      hook(0x4F48B9,function() log("blast",emu.getState()["cpu.x"] & 255) end)
      hook(0xC21F99,function() log("impact",ram(0).." "..ram(2)) end)
    else
      hook(0x4F491A,function()
        log("breath",ram(2).." "..(emu.getState()["cpu.x"] & 255))
      end)
      hook(0x4F494C,function() log("reduced",emu.getState()["cpu.a"] & 255) end)
    end
    hook(0x47DA00,function() log("return",table.concat({ram(0),ram(1),ram(2)}," ")) end)
    hook(0x4E4310,function() log("strike",ram(0)) end)
    hook(0x4E4323,function() log("scaled",ram(0)) end)
    local previous
    emu.addEventCallback(function()
      local t = now()
      if t < 1620 then return end
      if t == 1620 then
        set(0x8604,100)
        set(0x8618,100)
        for i=0,18 do if i ~= actor then set(0x86E1+i,100) end end
        if protection == "line" then
          -- Put a sleeping Bean Bandit directly behind Shiren.
          local origin, dest = 0x945F+13+64*25, 0x945F+21+64*17
          if ram(origin) ~= 17 or ram(dest) ~= 128 or ram(0x85A1+17) ~= 56 then
            return fail("unexpected second target")
          end
          set(origin,128) set(dest,17)
          set(0x85B5+17,21) set(0x85C9+17,17)
        end
        if seals then
          local s = ram(0x894F)
          set(0x8C0C+s,ram(0x8C0C+s) | 0x20)
          for i,id in ipairs(seals) do set(0x8F0C+s+(i-1)*128,id) end
        end
      elseif pair and t == 2460 then
        set(0x86E1+actor,0)
        set(0x8731+actor,0)
      end
      local state
      if arrows then
        state = table.concat({ram(0x8604),ram(0x85F1+actor),ram(0x893D),ram(0x8971),
                              ram(0x8972),ram(0x85B5+actor),ram(0x85C9+actor)}," ")
        if t == 2100 or t == 2820 then
          local floor,second = ram(0x9EDF+20+64*17),ram(0x8950)
          local s = floor < 128 and floor or second
          log("arrows",table.concat({floor,second,s < 128 and ram(0x8B8C+s) or 255,
                                    s < 128 and ram(0x8C8C+s) or 0}," "))
          if protection == "miss" or protection == "drop" then set(0x86E1+actor,100) end
        end
        if archer and protection == "line" and (t == 1620 or t == 2100) then
          log("line",table.concat({ram(0x85F1+17),ram(0x85A1+actor),ram(0x8619+actor)}," "))
        end
        if archer and (t == 3090 or t == 3320) then
          log("ammo",table.concat({ram(0x8950),ram(0x8973),ram(0x9EDF+21+64*16)}," "))
        end
      else
        state = table.concat({ram(0x8604),ram(0x85F1+actor),ram(0x8971),
                              ram(0x8970),ram(tank and 0x89A4 or 0x89A3)}," ")
      end
      if state ~= previous then log("health",state) previous = state end
    end,emu.eventType.endFrame)
    if pair then
      press(2130,"x") press(2230,"a") press(2300,"down") press(2390,"a") press(2500,"a")
      if bandit then
        if protection == "control" then
          message(2580,"hit")
        end
        message(2650,"return")
        press(2730,"a")
        message(2800,"splash")
        return protection == "control" and 2840 or 2810
      end
      message(2590,"pair")
      if tank then
        if level == 1 then press(2720,"wait",5) end -- Old Man Tank skips a turn
        -- Wait for the last shell in the volley before reading both lines.
        message(({2870,2720,2770,2820})[level],"splash")
        return 2900
      end
      message(2740,"fire")
      return 2760
    end
    if arrows then
      if bandit and (level == 1 or protection == "walk") then
        if protection == "near" then message(2100,"melee") end
        return 2140
      end
      local kind = archer and ((foe == "bowya" and 15 or 16)+level) or
                   ({[2]={16,16,17,18},[3]={17,17,19,20},[4]={19,19,20,20}})[level][tonumber(choice)+1]
      if protection == "miss" or protection == "drop" then
        if kind == 18 then return 2140 end -- Silver passes through
        message(2100,"miss")
        if kind == 19 then return 2140 end -- Bomb explodes
        press(2170,"x") press(2240,"down") press(2330,"a")
        shot(2420,"floor",24,45,221,82)
        press(2490,"a")
        message(2550,"pickup")
        press(2640,"x") press(2740,"a")
        bag(2820,"items",2)
        if archer then
          press(2850,"down") press(2910,"a") press(2990,"a")
          message(3070,"equipped")
          press(3180,"l")
          message(3290,"fired")
          press(3360,"l")
          message(3440,"empty")
          return 3460
        end
        return 2850
      end
      local delay = protection == "far" and 200 or 0
      if delay > 0 then press(2170,"wait",5) end
      if protection == "back" or protection == "both" or protection == "guard" then
        message((bandit and 2028 or 2030),"hit")
        message(2110,"effect")
        if bandit then return 2140 end
        press(2170,"a")
        message(2260,"defeat")
        return 2290
      end
      message(2110+delay,"hit")
      if slots and protection == "near" then
        press(2180,"a") message(2300,"effects")
        if continued then press(2350,"a") message(2440,"continued") end
        if watch then
          press(2570,"wait",1) press(2740,"wait",1)
          local skips = foe == "bowya" and slots:find("L")
          message(skips and 2850 or 2680,"next")
          return 2910
        end
        if continued then return 2470 end
        return 2340
      end
      if kind == 20 or (protection == "line" and kind == 18) then
        press(2170,"a")
        message(2270,"effect")
        if protection == "line" and foe == "kid" then
          press(2340,"a") message(2430,"defeat")
          press(2500,"a") message(2600,"promotion")
          return 2620
        end
        return 2300
      end
      return 2140+delay
    end
    if tank then
      if level == 4 and (protection == "back" or protection == "both" or protection == "guard") then
        message(2240,"result")
        press(2310,"a")
        message(2400,"defeat")
        press(2460,"a")
        message(2560,"level")
        return 2620
      end
      -- Fast Tanks can fire repeatedly. Capture the last hit before
      -- the single-shot messages disappear on the lower levels.
      message(level < 3 and 2120 or 2160,"result")
      return 2190
    end
    -- A Flame Priest's melee message can already be gone at frame 2140.
    message(foe == "priest" and 2080 or 2140,"response")
    if slots and (page == "more" or continued) then
      press(2180,"a") message(2300,"effects")
      if continued then
        press(2350,"a") message(2440,"continued")
        return 2470
      end
      return 2340
    end
    if protection == "finish" then
      press(2220,"wait",5)
      message(2390,"second")
      press(2420,"a")
      message(2520,"defeat")
      press(2580,"a")
      message(2700,"level")
      return 2720
    end
    return 2160
  end
  if hermit then
    local repeats = trial == "stack" or trial == "bracer"
    -- Use the last successful roll for the caster's level. The game
    -- checks line of sight, the shield and the current status itself.
    hook(0xC26B38,function()
      local cpu = emu.getState()
      if now() > 1900 and (cpu["cpu.x"] & 255) == actor then
        local limit = cpu["cpu.a"] & 255
        log("roll",limit)
        set(0,limit)
      end
    end)
    hook(0xC22EE8,function()
      -- Natural or bracer healing has run, before any ongoing loss.
      if now() >= 1950 then
        log("tick",table.concat({ram(0x89B4),ram(0x89B5),ram(0x8604)}, " "))
      end
    end)
    local previous
    emu.addEventCallback(function()
      local t = now()
      if t == 1620 then
        -- Give Shiren room both to heal and to survive repeated casts.
        set(0x8604,60)
        set(0x8618,100)
        for i=0,18 do
          if i ~= actor then set(0x86E1+i,100) end
        end
        if trial == "cure" then
          set(0x8C0C+119,ram(0x8C0C+119) | 0x20)
          set(0x8F0C+119,36) -- Cure seal on the Bronze Shield
        end
      end
      if t == 2010 and not repeats and trial ~= "echo" then
        set(0x86E1+actor,100) -- isolate one cast while the timer runs
      end
      if t < 1620 then return end
      local state = table.concat({ram(0x8604),ram(0x89B4),ram(0x89B5),
          ram(0x85F1+actor),ram(0x8971),ram(0x8972)}, " ")
      if state ~= previous then
        log("condition",state)
        previous = state
      end
    end,emu.eventType.endFrame)
    message(2050,"cast")
    if trial == "echo" then
      press(2160,"a")
      message(2230,"damage")
      press(2350,"wait",5)
      message(2430,"again")
      press(2520,"a")
      message(2600,"second")
      return 2640
    elseif repeats then
      for t=2140,3130,165 do press(t,"wait",5) end
      message(3210,"again")
      shot(3220,"hp",95,14,78,13)
      return 3260
    elseif extra then
      press(2200,"x")
      press(2310,"a")
      press(2400,"down")
      press(2480,"a")
      shot(2530,"use",195,45,50,70)
      press(2590,"a")
      message(2706,"drink")
      if trial ~= "medical" then
        press(2740,"a")
        message(2800,"relief")
      end
      snapshot(2830)
      return 2850
    end
    -- Other -> Info -> Status shows the live remaining turn count.
    press(2190,"x")
    press(2300,"right")
    press(2380,"down")
    press(2450,"a")
    press(2570,"a")
    shot(2650,"status",17,45,218,154)
    press(2730,"b")
    press(2820,"b")
    press(2910,"b")
    press(3010,"wait",105)
    shot(3180,"hp",95,14,78,13)
    return 3210
  end
  if mage then
    -- Select a staff action and one occupied entry at CPU $C3:4C00.
    -- The game checks the shield, chooses the target and applies the effect.
    hook(0xC26A9F,function()
      if now() > 1900 and (emu.getState()["cpu.x"] & 255) == actor then set(0,0xC0) end
    end)
    hook(0xC31F10,function() set(0,slot) end)
    hook(0xC31F26,function()
      log("cast",table.concat({emu.getState()["cpu.x"] & 255,ram(0),ram(1)}, " "))
    end)
    local drain = (level == 3 and slot == 0) or (level == 4 and slot == 7)
    local function state(who)
      local values = {}
      -- Type, position, HP, max HP, level, true level, blindness, confusion,
      -- sleep, haste, speed, abilities enabled, appearance and paralysis.
      for _,addr in ipairs({0x85A1,0x85B5,0x85C9,0x85F1,0x8605,0x8619,0x862D,
                            0x86A5,0x86B9,0x86E1,0x86F5,0x876D,0x8781,0x87A9,0x8731}) do
        values[#values+1] = ram(addr+who)
      end
      log(who == actor and "caster" or "shiren",table.concat(values," "))
    end
    emu.addEventCallback(function()
      if now() == 1630 and drain then
        -- Start above the level floor to distinguish a one- and three-level loss.
        set(0x862C,5)
        set(0x8640,5)
        set(0x8654,60)
        set(0x8604,35)
        set(0x8618,35)
      end
      if now() ~= 1965 and now() ~= 2000 then return end
      state(19)
      state(actor)
      log("effects",table.concat({ram(0x8971),ram(0x8998),ram(0x899A),ram(0x899B),
          ram(0x89B2)}, " "))
      local tile = ram(0x9EDF+21+64*17)
      if tile < 128 then
        log("drop",table.concat({ram(0x8B8C+tile),ram(0x8C8C+tile),ram(0x8D0C+tile)}, " "))
      end
    end,emu.eventType.endFrame)
    -- Stop before a sleeping or paralyzed player skips into another cast.
    if item == 23 and ((level == 2 and (slot == 2 or slot == 3)) or
                       (level == 3 and slot == 1)) then
      message(2050,"spell")
      return 2060
    end
    if level == 2 and slot == 4 and item == 23 then
      message(2080,"spell")
      message(2120,"fallen")
      return 2125
    end
    message(2160,"spell")
    if drain and item == 31 then
      press(2200,"a")
      message(2300,"form")
      return 2320
    end
    return 2180
  end
  if gaze then
    -- Gaze compares the attack byte with $55. With both items equipped
    -- exercise hypnosis on the second turn, after the shield goes on.
    hook(0xC2240C, function()
      if phase == "both" and ram(0x8971) == 125 then set(0,0x54) end
      log("roll",ram(0))
    end)
    -- A zero result from AND #$30 makes Shiren attack straight ahead.
    -- Set a single bit on the first draw for the inventory cases only.
    local draws
    hook(0x467614, function()
      if phase ~= "gaze" and now() < 2100 then set(0xB6,ram(0xB6) | 0x10) end
      log("choice",ram(0xB6) & 0x30)
      if ram(0xB6) & 0x30 ~= 0 then draws = 0 end
    end)
    hook(0xC3F6D1, function()
      if not draws then return end
      draws = draws+1
      -- The first draw chooses a target. The second chooses the item.
      if draws == 2 and (phase == "gaze_herb" or phase == "gaze_staff") then
        set(0,255)
      end
    end)
    hook(0xC24DBB, function()
      if draws ~= 2 then return fail("unexpected hypnosis draws") end
      draws = nil
      log("slot",emu.getState()["cpu.x"] & 255)
    end)
    local previous
    emu.addEventCallback(function()
      if now() < 1620 then return end
      local flags = ram(0x89B3) .. " " .. ram(0x86B9+actor)
      if flags ~= previous then
        log("hypnosis",flags)
        previous = flags
      end
    end,emu.eventType.endFrame)
    local function inspect(t)
      snapshot(t)
      emu.addEventCallback(function()
        if now() ~= t then return end
        -- Equipped shield, bracer, HP, Power, slowdown, monster HP,
        -- charges remaining in the second slot and its target's seal flag.
        log("outcome",table.concat({ram(0x8971),ram(0x8972),ram(0x8604),ram(0x893D),
            ram(0x8998),ram(0x85F1+actor),ram(0x8C8C+125),ram(0x8781+actor)}, " "))
      end,emu.eventType.endFrame)
    end
    if item == 160 then
      message(2050,"hit")
      if phase == "both" then
        press(2130,"x")
        press(2230,"a")
        press(2300,"down")
        press(2390,"a")
        press(2500,"a")
        message(2520,"shield")
      else
        press(2100,"wait",4)
      end
      local t = phase == "both" and 2620 or 2180
      message(t,"blocked")
      press(t+70,"x")
      press(t+170,"a")
      bag(t+240,"after",2)
      inspect(t+240)
      return t+270
    end
    if phase == "gaze" or phase:match("^gaze_") then
      message(1995,"hypnosis")
    end
    if phase == "gaze_chain" then
      message(2090,"removed")
      inspect(2090)
      press(2120,"a")
      message(2160,"again")
      message(2300,"read")
      inspect(2300)
      press(2410,"a")
      message(2490,"dodge")
      press(2620,"x")
      press(2720,"a")
      bag(2820,"after",1)
      inspect(2820)
      return 2850
    elseif phase == "gaze_herb" then
      message(2120,"drink")
      press(2160,"a")
      message(2310,"effect")
      inspect(2310)
      return 2380
    elseif phase == "gaze_staff" then
      message(2170,"wave")
      inspect(2170)
      return 2230
    elseif phase == "gaze" then
      message(2070,"attack")
      inspect(2070)
      return 2090
    end
    message(2070,"reflected")
    inspect(2070)
    return 2090
  end
  if daikon then
    -- Trigger one ranged attack. Keep normal movement rolls afterwards.
    local first = true
    hook(0xC26DA3, function()
      if first and now() > 1602 and (emu.getState()["cpu.x"] & 255) == actor then
        first = false
        set(0,ram(0) & 0xF8)
      end
    end)
    hook(0xC22322, function() log("throw",ram(0)) end)
    -- Higher levels test a seven-bit random number against $60. Misfire
    -- skips the roll entirely. Level 1 uses ordinary projectile handling.
    local miss = phase == "confusion_drop" or phase == "sleep_drop" or phase == "seed_drop"
    hook(0x4E4712, function() set(0xB6,miss and 0x60 or 0x5F) end)
    hook(0x4E4716, function() log("aim",emu.getState()["cpu.a"] & 255) end)
    hook(0x4E4776, function() log("landing",emu.getState()["cpu.a"] & 255) end)
    hook(0xC33396, function() log("projectile",ram(0x8B8C+ram(0))) end)
    local previous
    emu.addEventCallback(function()
      if now() < 1620 then return end
      -- HP, Power, slowdown, confusion, sleep, frenzy and Shiren's X.
      local state = table.concat({ram(0x8604),ram(0x893D),ram(0x8998),ram(0x86CC),
                                  ram(0x86F4),ram(0x88C0),ram(0x85C8)}, " ")
      if state ~= previous then
        log("condition",state)
        previous = state
      end
      if now() == 1620 or now() == 2000 or now() == 2800 then
        local tile = ram(0x9EDF+20+64*17)
        local second = ram(0x8950)
        local function kind(s) return s < 128 and ram(0x8B8C+s) or 255 end
        log("items",table.concat({ram(0x8971),ram(0x8972),tile,kind(tile),
                                  second,kind(second)}, " "))
      end
    end,emu.eventType.endFrame)
    if miss or item == 170 then
      message(2100,"fell")
      press(2170,"x")
      press(2240,"down")
      press(2330,"a")
      shot(2420,"floor",24,45,221,82)
      press(2490,"a")
      message(2550,"pickup")
      press(2640,"x")
      press(2740,"a")
      bag(2820,"items",2)
      return 2850
    end
    if level == 1 then
      message(2110,"hit")
      press(2180,"a")
      message(2260,"loss")
      press(2390,"a")
      message(2460,"slow")
      return 2510
    end
    if phase == "sleepy" then
      message(2025,"sleepy")
      message(2075,"asleep")
      message(2170,"awake")
      return 2200
    end
    if phase == "frenzy" then
      message(2040,"berserk")
      message(2100,"attack")
      message(2160,"counter")
      message(2210,"fallen")
      return 2230
    end
    message(2070,"effect")
    if phase == "dizzy" then
      for t=2110,2550,110 do press(t,"wait",3) end
      message(2670,"recovered")
      return 2710
    end
    return 2140
  end
  if gear then
    snapshot(2010)
    local function inspect(t,rows)
      press(t,"x")
      press(t+100,"a")
      bag(t+185,"after",rows or 1)
      snapshot(t+185)
      return t+210
    end
    if armor and not bracer then
      if level > 1 then
        press(2100,"wait",18)
        message(2220,"dropped")
        snapshot(2220)
        return 2350
      end
      local delay = phase == "stuck" and 220 or 0
      if delay > 0 then
        press(2100,"a")
        message(2160,"discovery")
        press(2210,"a")
        message(2280,"curse")
      end
      for t=2100,2320,110 do press(t+delay,"wait",18) end
      message(2160+delay,"attack")
      message(2250+delay,"dodge")
      message(2430+delay,"dropped")
      snapshot(2430+delay)
      for t=2480,2880,100 do press(t+delay,"left") end
      message(2940+delay,"pickup")
      press(3010+delay,"x")
      press(3120+delay,"a")
      bag(3180+delay,"recovered",1)
      snapshot(3180+delay)
      if delay > 0 then return 3220+delay end
      press(3220,"a")
      press(3320,"a")
      message(3360,"replaced")
      return inspect(3510)
    end
    if bracer or extra == 108 then
      -- Equip the second item, or read Chrome and select the shield.
      press(2090,"x")
      press(2180,"a")
      press(2250,"down")
      press(2320,"a")
      press(2410,"a")
      if bracer then
        if armor then
          snapshot(2425)
          message(2430,"shield")
          message(2550,"result")
          return inspect(2640,2)
        end
        message(2440,"shield")
        if phase == "coat" then
          message(2540,"slime")
          press(2570,"a")
        end
        message(phase == "coat" and 2650 or 2520,"protected")
        return inspect(2770,2)
      end
      shot(2500,"target",16,45,222,33)
      press(2570,"a")
      -- The two lines of ID 2468 scroll continuously between these stops.
      message(2720,"read")
      press(2750,"wait",18)
      message(2789,"plated")
      snapshot(2789)
      press(2860,"wait",18)
      message(2940,"slime")
      press(2970,"wait",18)
      message(3050,"seal")
      snapshot(3050)
      if phase == "chrome" then return inspect(3120) end
      for t=3080,3410,110 do press(t,"wait",18) end
      message(3500,"rusted")
      return inspect(3580)
    end
    if family == 36 then
      for t=2100,2320,110 do press(t,"wait",22) end
      message(2470,"cursed")
      snapshot(2470)
      press(2570,"x")
      press(2670,"a")
      bag(2730,"marked",extra and 2 or 1)
      if phase == "purify" then
        press(2770,"down")
        press(2870,"a")
        press(2970,"a")
        message(3050,"read")
        snapshot(3050)
        press(3170,"a")
        message(3200,"lifted")
        message(3340,"again")
        return inspect(3410)
      end
      press(2770,"a")
      shot(2830,"remove",199,45,45,66)
      press(2870,"a")
      message(2940,"blocked")
      return inspect(3120)
    end
    -- Three hits take Bronze from +2 through zero to -1. Repeat on Leather.
    for t=2100,2870,110 do press(t,"wait",22) end
    message(2280,"slime")
    message(2390,"result")
    snapshot(2390)
    snapshot(2710)
    snapshot(2940)
    return inspect(3010)
  elseif shield then
    for t=2100,2300,100 do press(t,"wait",40) end
    if phase == "theft" then
      message(2180,"theft")
      -- Wait until the lost item has finished scrolling to the top.
      message(2240,"loss")
    end
    snapshot(2180)
    press(2490,"x")
    press(2600,"a")
    bag(2700,"after",2)
    snapshot(2700)
    return 2740
  elseif money then
    press(1640,"wait",144)
    message(1810,"theft")
    press(1850,"wait",20)
    message(1890,"loss")
    snapshot(1920)
    shot(1930,"balance",188,14,54,16)
    return 1950
  elseif phase == "rice" then
    press(1640,"wait",44)
    -- Allow the dodge window to finish opening before the next message at 1676.
    message(1674,"dodge")
    message(1790,"changed")
    press(1830,"x")
    press(1940,"a")
    bag(2070,"after",1)
    snapshot(2070)
    return 2100
  end

  -- The Wreckers step onto a floor item, then throw Weeds. Advance the
  -- two-line message window between attacks, including misses and damage.
  local pot = phase == "pot"
  press(1640,"wait",140)
  for t=1820,pot and 2820 or 2420,100 do press(t,"wait",18) end
  message(1770,"hit")
  if not pot then
    message(2190,"miss")
    message(2470,"changed")
    press(2620,"x")
    press(2720,"a")
    bag(2770,"after",1)
    snapshot(2790)
    press(2820,"a")
    press(2960,"a")
    message(3070,"drink")
    snapshot(3100)
    return 3120
  end
  for i,t in ipairs({1890,2190,2390,2590}) do
    message(t,"weed"..i)
    snapshot(t)
  end
  message(2800,"full_hit")
  message(2910,"damage")
  press(3080,"x")
  press(3180,"a")
  bag(3250,"full",1)
  press(3280,"a")
  press(3420,"a")
  bag(3510,"inside",4)
  snapshot(3510)
  return 3540
end
