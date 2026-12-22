-- Identification and Fusion Pot recipes on the first two dungeon floors.
return function(phase, press, shot, hook, ram, log, fail, now)
  local route, resume = phase:gsub("_resume$", "")
  local scroll, pot = route == "identify", route == "id_pot"
  -- Individual item flags at $7E:8C0C differ from the recipe's state mask.
  local blessed, cursed = 0x80, 0x40
  -- Each ingredient specifies type, optional amount, then status.
  local conditions = {
    revive={{40}, {55,0,blessed}}, plain={{40}, {55}},
    curse_pair={{113,0,cursed}, {92,0,cursed}}, one_curse={{113,0,cursed}, {92}},
    blank={{112,0,cursed}, {53,0,blessed}}, rewind={{112}, {53,0,blessed}},
    trap_seal={{151}, {93,0,blessed}}, plain_trap={{151}, {93}},
    full={{151}, {93,0,blessed}}
  }
  local test, full = conditions[route], route == "full"
  local delay = full and 620 or 0  -- one more Put In on 1F
  local separate = route == "mismatched" or route == "backwards" or full
                   or route == "plain" or route == "one_curse" or route == "plain_trap"
  local inspectOnly = route == "cap" or route == "maps" or route == "poison"
                      or route == "mismatched" or route == "backwards"
                      or (test and not full and route ~= "trap_seal")
  local staff, dig = route == "staff", route == "dig"
  local function go(keys)
    for t, key in pairs(keys) do press(t, key) end
  end
  local function bag(t, name, rows)
    -- The bell and skull occupy the tile immediately left of the name.
    shot(t, name, test and 25 or 33, 46, test and 152 or 144, 16 * (rows or 1))
  end
  local function message(t, name)
    shot(t, name, 15, 180, 225, 34)
  end
  local function snapshot(t)
    emu.addEventCallback(function()
      if now() ~= t then return end
      log("position", table.concat({ram(0xD5F9), ram(0xD5F2), ram(0x85C8), ram(0x85DC)}, " "))
      local slots = {ram(0x894F), ram(0x8950), ram(0x8951)}
      if full then slots[4] = ram(0x8952) end
      log("bag", table.concat(slots, " "))
      if scroll or pot then log("known", emu.read(0xB16800+158, emu.memType.snesMemory)) end
      -- Item records are parallel arrays of 128 bytes. Track the base even
      -- while it's nested, plus the second item and the pot while in use.
      local function item(i)
        local data = {i, ram(0x8B8C+i), ram(0x8C0C+i), ram(0x8C8C+i),
                      ram(0x8D8C+i), ram(0x8E0C+i)}
        for j = 0, 7 do data[#data+1] = ram(0x8F0C+i+128*j) end
        log("item", table.concat(data, " "))
      end
      item(119)
      -- A replacement can occupy the second item's slot. In a failed
      -- combination it stays linked to the first item inside the pot.
      if ram(0x8E0C+126) == 125 or ram(0x8E0C+119) == 125 then item(125) end
      for _, slot in ipairs(slots) do
        if slot ~= 119 and slot < 128 then item(slot) end
      end
    end, emu.eventType.endFrame)
  end

  go({[1000]="a", [1170]="a", [1340]="a"})
  if resume == 1 then
    -- Reopen in a new process without any WRAM edits or item hooks.
    snapshot(1570)
    if scroll then
      go({[1640]="x", [1770]="a", [1860]="a", [1990]="up", [2070]="a"})
      bag(1830, "identified")
      shot(2210, "info", 15, 86, 225, 81)
      return 2240
    end
    go({[1680]="x", [1770]="a", [1860]="a", [2000]="a"})
    bag(1830, "pot")
    bag(2070, "contents", separate and 2 or 1)
    if inspectOnly then return 2090 end

    -- Face a wall, toss the pot, walk onto the drop and inspect or use it.
    -- Different ingredients change the map rolled on 2F.
    local north = dig or route == "trap_seal" or route == "ghostplant" or full
                  or route == "sleep" or route == "daze" or route == "blind" or route == "mirage"
                  or route == "shield_blind" or route == "shield_mirage"
                  or route == "seal" or route == "slow" or route == "slow_staff"
                  or route == "shield_seal" or route == "shield_slow" or route == "shield_slow_staff"
    local steps = north and {"up","up","up"} or
                  ({bracer={"down","right","left"}, staff={"right","up","down"}})[route]
                  or {"left","left","left"}
    go({[1580]=steps[1], [2100]="b", [2200]="a", [2250]="down", [2300]="down",
        [2350]="a", [2720]=steps[2], [2900]=steps[3]})
    shot(2330, "toss", 199, 45, 45, 98)
    message(2405, "broken")
    -- In the Dig run an enemy attack replaces the pickup at frame 2941.
    message(staff and 2800 or north and 2925 or 3010, "pickup")
    -- A rejected scroll drops one tile west of the full bracer.
    local extra = full and 300 or 0
    if full then
      press(3120, "left")
      message(3150, "scroll_pickup")
    end
    go({[3120+extra]="x", [3200+extra]="a", [3290+extra]="a"})
    bag(3260+extra, "recovered", full and 2 or 1)
    if staff then
      go({[3420]="a", [3950]="x", [4280]="x", [4380]="a"})
      shot(3360, "actions", 199, 45, 45, 82)
      message(3480, "wave")
      message(3590, "damage")
      snapshot(3590)
      bag(4460, "used")
      snapshot(4460)
      return 4480
    end
    go({[3380+extra]="up", [3460+extra]="a"})
    shot(3590+extra, "info", 15, 46, 225, 159)
    snapshot(3590+extra)
    return 3610+extra
  end

  -- Replace creation arguments for the starting item and nearby drops on
  -- 1F. Leave capacity, seals, identification and aliases to the game.
  local pairsByRoute = {
    identify={{158}, {87}}, id_pot={{158}, {184,4}},
    sword={{4,2}, {7,3}}, reverse={{7,3}, {4,2}},
    pierce={{3,6}, {156}}, misfire={{3,6}, {170}}, club={{3,3}, {214,3}},
    ghostplant={{7,6}, {64}}, ghosttoss={{7,6}, {170}},
    sleep={{3,6}, {63}}, daze={{3,6}, {62}},
    blind={{3,6}, {67}}, mirage={{3,6}, {68}},
    shield_blind={{23,2}, {67}}, shield_mirage={{23,2}, {68}},
    seal={{3,6}, {124,4}}, slow={{3,6}, {61}}, slow_staff={{3,6}, {142,4}},
    shield_seal={{23,2}, {124,4}}, shield_slow={{23,2}, {61}}, shield_slow_staff={{23,2}, {142,4}},
    shield={{22,2}, {27,3}}, bracer={{151}, {152}},
    staff={{141,4}, {141,6}}, cap={{141,95}, {141,8}},
    mismatched={{141,4}, {143,6}}, maps={{119}, {118}},
    poison={{141,4}, {61}}, dig={{4,2}, {143,5}}, backwards={{143,5}, {4,2}}
  }
  local pair = test or assert(pairsByRoute[route])
  local gear = {[175]=pair[1], [97]=pair[2]}
  if full then gear[176] = {63} end  -- Sleep Herb
  if not scroll and not pot then gear[16] = {192,4} end
  local function set(addr, value) emu.write(addr, value, emu.memType.snesWorkRam) end
  hook(0xC30295, function()
    local item = gear[ram(0)]
    if item and now() < 1590 then
      set(0, item[1])
      set(1, item[2] or 0)
      set(2, 0)
    end
  end)
  if test then
    emu.addEventCallback(function()
      if now() ~= 1590 then return end
      for i, slot in ipairs({119, 125}) do
        local flags = ram(0x8C0C+slot)
        if ram(0x8B8C+slot) ~= pair[i][1] or flags & 0xC0 ~= 0 then
          return fail("unexpected ingredient or initial status")
        end
        if pair[i][3] then set(0x8C0C+slot, flags | pair[i][3]) end
      end
      if full then
        -- Move the generated herb into the bag. Its actual fusion fills
        -- the second slot before we try the blessed Trap Scroll.
        if ram(0x9EDF+1832) ~= 124 or ram(0x8B8C+124) ~= 63 or ram(0x8950) ~= 255 then
          return fail("unexpected Sleep Herb location")
        end
        set(0x9EDF+1832, 128)
        set(0x8950, 124)
      end
    end, emu.eventType.endFrame)
  end
  press(1640, "up")
  if scroll then
    go({[1970]="x", [2040]="a", [2100]="down", [2180]="a", [2280]="a",
        [2430]="a", [2650]="a", [2890]="a", [3080]="a", [3300]="x",
        [3370]="a", [3450]="a", [3520]="up", [3610]="a", [3820]="b",
        [3930]="b", [4030]="b"})
    bag(2140, "unknown", 2)
    snapshot(2140)
    shot(2250, "read", 199, 45, 45, 66)
    shot(2390, "target", 16, 45, 222, 33)
    message(2580, "reading")
    message(2800, "alias")
    message(3010, "reveal")
    bag(3410, "identified")
    snapshot(3410)
    shot(3750, "info", 15, 86, 225, 81)
  else
    if not pot then go({[1970]="up", [2070]="right"}) end
    go({[2260]="x", [2330]="a", [2360]=pot and "down" or "up", [2410]="a",
        [2500]="down", [2570]="a", [2750]="a"})
    bag(2380, "items", pot and 2 or full and 4 or 3)
    snapshot(2380)
    shot(2640, "target", 16, 45, 222, pot and 33 or full and 65 or 49)
    message(2800, "insert")
    if pot then
      press(3020, "a")
      bag(2910, "remaining")
      bag(3110, "identified")
      snapshot(3110)
      return 3130
    end
    snapshot(2800)
    bag(3070, "after_first", full and 3 or 2)
    go({[3110]="down", [3190]="a", [3370]="a"})
    message(3420, "combine")
    snapshot(3420)
    if full then
      bag(3680, "after_second", 2)
      go({[3730]="down", [3810]="a", [3990]="a"})
      shot(3900, "last_target", 16, 45, 222, 33)
      message(4040, "third")
      snapshot(4040)
    end
    bag(3680+delay, "remaining")
    press(3730+delay, "a")
    bag(3800+delay, "contents", separate and 2 or 1)
    for _, t in ipairs({3830,3910,3980,4060}) do press(t+delay, "b") end
  end

  -- Provide a nearby exit. Use the game's own suspend window on entry to 2F.
  emu.addEventCallback(function()
    if now() ~= 4170+delay then return end
    local p = ram(0x85C8) + 64 * ram(0x85DC)
    if ram(0xA95F+p+1) ~= ram(0xA95F+p) or ram(0x945F+p+1) ~= 128 then
      return fail("expected a free neighboring tile")
    end
    set(0x9EDF+p+1, 0x83)
  end, emu.eventType.endFrame)
  for t,key in pairs({[4210]="right", [4350]="a", [5040]="x", [5120]="right",
                       [5200]="down", [5290]="a", [5420]="up", [5550]="a"}) do
    press(t+delay, key)
  end
  shot(5780+delay, "suspended", 15, 182, 225, 28)
  snapshot(5780+delay)
  return 5800+delay
end
