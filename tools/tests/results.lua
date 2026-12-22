-- End-of-run tests. No fixture edits a score, a result flag, or a saved record.
return function(phase, press, shot, hook, ram, log, fail, now)
  local function set(at,v) emu.write(at,v,emu.memType.snesWorkRam) end
  local function at(t,fn)
    emu.addEventCallback(function() if now()==t then fn() end end,emu.eventType.endFrame)
  end
  local function message(t,name) shot(t,name,15,180,225,34) end
  if phase=="impasse_return" then
    -- Inspect the real Condor badge. Walk out of the inn to the sign
    -- with the same journal, without supplying any flags or records.
    for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
    shot(1110,"badge",40,153,192,13)
    shot(1470,"inn",60,67,129,30)
    at(1600,function()
      if ram(0xD5F9)~=8 or ram(0xD5EC)~=49 or ram(0xD2AB)&9~=1 then
        fail("wrong post-Condor journal")
      end
    end)
    press(1740,"down",220)
    for i=0,4 do press(2200+i*45,"right") end
    press(2460,"up")
    hook(0x462123,function() log("board",ram(0)) end)
    hook(0xC62525,function()
      local id = ram(0)+256*ram(1)
      if id==3172 then log("score",ram(2)+256*ram(3)+65536*ram(4)+16777216*ram(5)) end
      if id==3173 then log("time",table.concat({ram(2),ram(3),ram(4)}," ")) end
    end)
    press(2550,"a") press(2690,"a")
    shot(2860,"selection",60,41,136,160)
    press(2910,"a") message(3060,"record")
    return 3150
  end
  if phase=="fei_return" then
    -- Continue from the cleared journal. No fixture writes on this boot.
    hook(0x463104,function() log("gate",ram(0)&8) end)
    hook(0x463200,function() log("blessing",ram(0xD52E)) end)
    hook(0x462123,function() log("board",ram(0)) end)
    hook(0xC62525,function()
      if ram(0)+256*ram(1)==3173 then log("time",table.concat({ram(2),ram(3),ram(4)}," ")) end
    end)
    for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
    -- This fresh journal has never talked to Fei. Decline the puzzle
    -- after his introduction and leave the house through the south door.
    for t=1800,3550,250 do press(t,"a") end
    press(3810,"b") press(4040,"b")
    press(4330,"down",115) press(4530,"right",270)
    press(4840,"down",30) press(4970,"left") press(5050,"up")
    at(5100,function()
      local p = 0x9EDF+30+17*64
      if ram(0xD5F9)~=8 or ram(0x85C8)~=31 or ram(0x85DC)~=18
          or ram(p)~=0xA4 or ram(p+1)~=0xA5 then return fail("missing Valley Inn signs") end
    end)
    press(5120,"a") message(5200,"blessing") press(5290,"a")
    shot(5370,"choices",155,45,90,85) press(5440,"b")
    press(5560,"left") press(5630,"up") press(5700,"a") press(5840,"a")
    for t=6010,6070,30 do press(t,"down") end
    shot(6140,"selection",60,41,136,160)
    press(6190,"a") message(6340,"record")
    return 6400
  end
  local board = tonumber(phase:match("^review_(%d)_"))
  if board then
    -- Press Down three times to select Rankings in a saved journal.
    for _,t in ipairs({950,1000,1050}) do press(t,"down") end
    press(1110,"a")
    for i=1,board do press(1250+i*38,"down") end
    shot(1670,"dungeon",34,44+16*board,132,16)
    press(1720,"a")
    local last = board==0 and phase~="review_0_clear_1"
    if last then
      -- The four 1F defeats finish last. The Condor rescue takes first.
      press(1950,"right") press(2180,"up")
    end
    shot(2390,"row",25,last and 128 or 48,207,16)
    press(2640,"a")
    shot(2840,"name",102,15,57,16)
    shot(2841,"details",15,119,225,95)
    return 2890
  end

  local function reward(stage)
    local slot = ram(0x894F)
    if slot >= 128 or ram(0x8950) ~= 255 then return fail("expected one reward") end
    log(stage,table.concat({ram(0x8B8C+slot),ram(0x8C8C+slot)}," "))
  end
  local meat = phase:match("^shrine_bag_")
  if meat or phase:match("^scroll_bag_") then
    -- Controller only. Check the stored item even when the name is unknown.
    for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
    at(1600,function()
      if ram(0xD5F9)~=8 or ram(0xD2AB)&(meat and 2 or 4)==0 then return fail("missing rescue") end
      reward("restored")
    end)
    press(1680,"x") press(1800,"a")
    shot(1920,meat and "meat" or "pot",33,46,144,16)
    press(2010,"a") press(2130,"up") press(2240,"a")
    shot(2380,"info",15,86,225,meat and 65 or 33)
    return 2450
  end

  local scroll = tonumber(phase:match("^clear_scroll_(%d+)$"))
  if phase=="before_scroll" then scroll=15 end
  local revisit = phase=="scroll_again"
  if revisit then scroll=99 end
  local shrine = tonumber(phase:match("^clear_shrine_(%d+)$"))
  local decline = phase=="decline_shrine"
  local dog = phase=="clear_shrine_99_dog"
  if decline or dog then shrine=99 end
  if phase=="before_shrine" then shrine=15 end
  local dungeon = shrine and 2 or scroll and 3 or tonumber(phase:match("^clear_(%d+)$"))
  local tank = phase=="tank"
  local road = not dungeon and not tank
  local function result(t)
    shot(t,"score",19,road and 182 or 54,216,33)
    return t+30
  end
  hook(0x49BE00,function()
    log("ranking_id",ram(0xD62C))
    log("run",table.concat({ram(0xD625),ram(0xD62B),ram(0xD5F2),ram(0xD5F9),ram(0x8604),
                            ram(0xD63F),ram(0xD63E),ram(0xD63D)}," "))
  end)
  hook(0xC6309E,function() log("insert",ram(0)+256*ram(1)) end)
  hook(0xC6323D,function() log("rank",ram(0xD613)) end)
  hook(0x49E680,function() log("clear",ram(0xD5F3)) end)
  if road then
    for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
    if phase=="tengu" then
      -- Wait on 1F without modifying the resumed state.
      press(1640,"x") press(1770,"b") press(1820,"wait",830)
      message(2330,"attack")
      return result(2990)
    end
    at(1602,function()
      local p = 0x9EDF+20+17*64
      if ram(0x85C8)~=20 or ram(0x85DC)~=17 or ram(0x8604)~=15 or ram(p)~=128 then
        return fail("unexpected 1F start")
      end
      set(0x8604,1)
      if phase=="hunger" then set(0x8943,0) set(0x8944,0)
      else set(p,0xE0+assert(({arrow=4,log=23})[phase])) end
    end)
    if phase=="hunger" then
      press(1660,"wait",35)
      message(1735,"fell")
      return result(3080)
    end
    -- Open Floor and use the trap underfoot.
    press(1660,"x") press(1750,"down") press(1840,"a") press(1970,"a")
    shot(1920,"step",45,67,85,20)
    message(2050,"trap")
    press(2140,"right") press(2260,"a")
    message(phase=="arrow" and 2220 or 2120,"fell")
    return result(phase=="arrow" and 3160 or 2900)
  end

  -- Follow the road out of Valley Inn with the default six-letter name.
  local d = tank and 15 or assert(dungeon)
  local floor = shrine or scroll or (d==6 and 50 or 99)
  if revisit then
    -- Continue the 16F journal. Waiting changes the map roll so there
    -- is room to place Gaibara on the square west of Shiren.
    for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
    press(1570,"wait",74)
    press(1700,"road",490) press(2300,"a") press(2430,"a") press(2560,"a")
    press(2630,"swap",30) press(2710,"right",30)
  else
    press(940,"left")
    for _,t in ipairs({1100,1200,1300}) do press(t,"a") end
    press(1920,"right") press(1980,"up") press(2040,"a") press(2180,"a") press(2240,"left")
    press(2320,"road",490) press(2880,"a") press(3010,"a") press(3140,"a")
    press(3210,"swap",30) press(3290,"right",30)
  end
  press(3410,"a")
  if d==1 then
    -- Waterfall Cave is route 10, index 20 (30F). Use the entrance
    -- from the Foot of the Rainbow at ROM file offset 0x455348.
    hook(0xC60AB1,function()
      if now()<3410 or now()>=3600 then return end
      if ram(0xD5EE)~=10 or ram(0xD5EC)~=2 then return fail("wrong Valley Inn exit") end
      set(0xD5EC,20) set(0xD5FE,20) set(0xD5F0,25) set(0xD5F1,36)
    end)
    shot(3540,"title",20,65,220,28)
    local exit = 15+4*64
    at(3850,function()
      if ram(0xD5F9)~=42 or ram(0xD5F2)~=30 or ram(0xD2AB)&1~=0
          or ram(0x85A1)~=40 or ram(0x85F1)~=250 or ram(0x85A1+10)~=191
          or ram(0x9EDF+exit)~=0x83 or ram(0xA95F+exit)~=0xF0 then
        return fail("unexpected Waterfall Cave encounter")
      end
      -- Leave the invisible event actor in slot 10 awake. Put the
      -- eight supporting monsters to sleep and give Mashoku Bug 1 HP.
      for i=11,18 do set(0x86E1+i,100) end
      set(0x85F1,1)
    end)
    press(3900,"up") press(3955,"up") press(4070,"right") press(4125,"right")
    message(4250,"dodge") press(4310,"a")
    -- Let the EXP lines scroll off and the level message settle before capturing it.
    message(4390,"hit") message(4530,"defeat") message(4720,"level")
    for t=4480,5140,155 do press(t,"a") end
    hook(0xC226D5,function() log("open_exit",ram(0x85F1)) end)
    for t=5360,5600,70 do press(t,"right") end
    for t=5680,5860,70 do press(t,"up") end
    message(5790,"katana")
    shot(5990,"stairs",22,45,64,35)
    at(6050,function()
      if ram(0x85C8)+64*ram(0x85DC)~=exit or ram(0xA95F+exit)==0xF0 then
        fail("Waterfall Cave exit did not open")
      end
    end)
    press(6150,"a")
    -- No more input. Watch the in-game rescue, then the ending and staff roll.
    hook(0xC14AB3,function() log("before_clear",ram(0xD2AB)&1) end)
    hook(0xC14AC9,function() log("after_clear",ram(0xD2AB)&1) end)
    hook(0xC40234,function() log("ending",ram(0xD5F9)) end)
    local caption
    hook(0xC4B94F,function() caption=ram(0)+256*ram(1) end)
    hook(0xC46336,function()
      if not caption or caption<1625 or caption>1655 then return end
      log("complete",caption)
      if caption==1626 or caption==1655 then shot(now()+8,"caption"..caption,0,184,256,39) end
    end)
    hook(0xC42E3C,function()
      log("credit",ram(1))
      if ram(1)==169 then shot(now()+180,"the_end",52,86,154,49) end
    end)
    return 30000
  end
  -- Select a native floor template before generation. Both rescues have
  -- separate 98F and 99F entries. Earlier test floors use its 2F template.
  hook(0xC60AB1,function()
    if now()<3410 or now()>=3600 then return end
    if ram(0xD5EE)~=10 or ram(0xD5EC)~=2 then return fail("wrong Valley Inn exit") end
    set(0xD5EE,d)
    local exact = d==16 or d==4 or ((scroll or shrine) and floor>=98)
    set(0xD5EC,exact and floor or d==19 and 1 or 2)
    set(0xD5FE,floor)
  end)
  hook(0xC60B03,function()
    if now()<3410 or now()>=3600 then return end
    if ram(0xD5F3)~=(d==16 and 18 or d) then return fail("wrong floor template") end
    set(0xD5EC,floor) set(0xD5F2,floor)
  end)
  if not revisit then shot(3540,"title",20,65,220,28) end
  if scroll or shrine then
    -- Both Naoki and Gaibara have a 16F threshold.
    local npc, area, bit = shrine and 82 or 72, shrine and 48 or 56, shrine and 2 or 4
    hook(shrine and 0xC1631D or 0xC15F74,function() log("spawn_floor",ram(0)) end)
    at(3850,function()
      local actor
      for i=0,18 do
        if ram(0x85A1+i)==npc and ram(0x85F1+i)>0 then actor=i end
      end
      if ram(0xD5F9)~=area or ram(0xD2AB)&bit~=(revisit and bit or 0) then
        return fail("unexpected rescue start")
      end
      if revisit then reward("previous")
      elseif ram(0x894F)~=255 then return fail("expected empty bag") end
      if floor==15 then
        if actor then fail("rescue NPC appeared before 16F") end
        return
      end
      if not actor then return fail("missing rescue NPC") end
      -- Bring the generated NPC next to Shiren and keep monsters asleep.
      local x,y = ram(0x85C8)-1,ram(0x85DC)
      local origin = 0x945F+ram(0x85B5+actor)+64*ram(0x85C9+actor)
      local dest = 0x945F+x+64*y
      if ram(origin)~=actor or ram(dest)~=128 then return fail("occupied encounter tile") end
      set(origin,128) set(dest,actor) set(0x85B5+actor,x) set(0x85C9+actor,y)
      for i=0,18 do if i~=actor then set(0x86E1+i,100) end end
    end)
    if floor==15 then return 3900 end
    local function dialogue(t,name) shot(t,name,15,147,225,66) end
    press(3920,"left") press(4000,"a")
    if revisit then
      -- The shortcut skips the normal inventory reset. Only check the
      -- repeat conversation and new gift in this disposable branch.
      press(4300,"a") press(4540,"a") press(4780,"a")
      dialogue(4420,"question") shot(4421,"yes",155,45,90,18)
      dialogue(4740,"answer") dialogue(4960,"gift")
      at(4960,function()
        local slot=ram(0x8950)
        if slot>=128 or ram(0x8B8C+slot)~=182 or ram(0x8C8C+slot)~=10 then
          fail("wrong repeat reward")
        end
      end)
      return 4980
    end
    hook(shrine and 0xC12A28 or 0xC10F99,function() reward("gift") end)
    hook(shrine and 0xC62C4F or 0xC62C95,function()
      log("rescue",ram(0xD2AB)&bit)
      reward("returned")
    end)
    if shrine then
      if decline then
        press(4300,"a") press(4440,"right") press(4520,"a")
        shot(4450,"no",155,45,90,18) dialogue(4620,"farewell")
        at(4840,function()
          if ram(0xD5F9)~=area or ram(0xD5EC)~=floor or ram(0x894F)~=255 or ram(0xD2AB)&bit~=0 then
            fail("declining Naoki changed the floor, bag or rescue flag")
          end
        end)
        return 4900
      end
      -- Use the native roll for Guard and set just the low random bit
      -- in a second 99F journal to exercise the Guard Dog branch.
      if dog then hook(0x498334,function() set(0xB6,ram(0xB6)|1) end) end
      for t=4300,6280,220 do press(t,"a") end
      if floor==16 then
        dialogue(4400,"question") shot(4401,"yes",155,45,90,18)
        dialogue(4840,"offer") dialogue(5280,"stay") dialogue(5500,"message")
      end
      dialogue(5060,"reward")
      shot(6160,"score",19,54,216,33)
      return 6610
    end
    for t=4300,8620,240 do press(t,"a") end
    if floor==16 then
      dialogue(4900,"rescue") dialogue(5380,"saruyama")
      dialogue(5790,"first") dialogue(5845,"second") dialogue(5900,"third")
      dialogue(5980,"pant") dialogue(6340,"offer") dialogue(7300,"message")
      message(7890,"champion")
    end
    dialogue(6580,"reward")
    shot(8560,"score",19,54,216,33)
    return 9150
  end
  local delta = (d==15 or d==5) and -1 or d==7 and 64 or 1
  at(3850,function()
    local p = ram(0x85C8)+64*ram(0x85DC)+delta
    if ram(0x945F+p)~=128 or ram(0x9EDF+p)~=(d==7 and 0x83 or 128) then
      return fail("unexpected target square")
    end
    if tank then return end
    -- Use the adjacent natural stairs on 10K Road. Elsewhere supply a
    -- stair tile. Keep monsters asleep on both Fei maps and Demon Cave.
    if d~=7 then set(0x9EDF+p,0x83) end
    if d==15 or d==5 or d==4 then for i=0,18 do set(0x86E1+i,100) end end
  end)
  press(3900,delta==-1 and "left" or delta==64 and "down" or "right")
  if tank then
    message(3973,"damage") message(4015,"fell")
  else
    shot(3990,"stairs",28,46,56,34)
    press(4030,"a")
  end
  if d==4 then
    -- 99F leads to a village. Walk to its existing staircase.
    hook(0xC15D54,function() log("before_clear",ram(0xD2AB)&8) end)
    hook(0xC15D6D,function() log("after_clear",ram(0xD2AB)&8) end)
    at(4370,function()
      if ram(0xD5EE)~=10 or ram(0xD5EC)~=115 or ram(0xD2AB)&8~=0
          or ram(0x9EDF+47+17*64)~=0x83 then return fail("wrong Final Problem village") end
    end)
    press(4940,"right",90) press(5050,"up",100)
    shot(5150,"exit",28,46,56,34)
    for t=5260,7010,250 do press(t,"a") end
    shot(5900,"score",19,54,216,33)
    shot(6130,"inn",60,67,129,30)
    shot(6440,"mamul",15,147,225,66)
    shot(6940,"house",15,147,225,66)
    return 7160
  end
  for t=4350,5070,360 do press(t,"a") end
  if not tank then shot(4450,"champion",23,175,205,33) end
  return result(5340)
end
