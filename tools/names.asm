; FD2FSMB v2.48. HiROM CPU bank $57 maps directly to file offset $570000.
; Assemble a single upper half-bank. The Python installer reads the vectors.
.memorymap
  defaultslot 0
  slotsize $8000
  slot 0 $8000
.endme
.rombankmap
  bankstotal 1
  banksize $8000
  banks 1
.endro
.65816
.bank 0 slot 0
.org 0
.dw saveName, clearName, readName, resetRanks, insertRank, printName, glyphShift, codeEnd

.define NAME $b66360
.define VALID $b66366
.define RANKS $b66100
.define READY $b66358
.define BUFFER $b66370

; All journal slots in v2.48 point to $B0:7B58. Keep its five-byte VALID
; signature and the original four-byte name and XOR checksum intact.
saveName:
  php
  rep #$20
  lda.w #0
  sta.l VALID
  lda.b $00
  sta.l NAME
  lda.b $02
  sta.l NAME+2
  lda.b $04
  sta.l NAME+4
  lda.w #$4e01
  sta.l VALID
  plp
  jml $c3e794
clearName:
  php
  rep #$20
  lda.w #0
  sta.l VALID
  plp
  jml $c3e794

; Shiren substitution in the main text interpreter. $DA points at DP $00.
readName:
  jsl $c3e782
  jsr validName
  bcc @short
  lda.l NAME
  cmp.b $00
  bne @short
  lda.l NAME+2
  cmp.b $02
  bne @short
  lda.l NAME+4
  bra @end
@short:
  lda.w #$ffff
@end:
  sta.b $04
  rtl

validName:
  lda.l VALID
  cmp.w #$4e01
  bne @no
  sec
  rts
@no:
  clc
  rts

; End of the native board reset. Let the hack initialize bank B6 on its
; own schedule. Rebuild metadata lazily after that version check.
resetRanks:
  sta.l $b37f58
  lda.b #0
  sta.l READY
  rtl

; 10 boards * 20 rows * (5th byte, 6th byte, flag).
; $FF = legacy, $01 = player, $80..95 = English ROM preset.
; On first use only, recognize seeds by prefix and score at their original
; positions. Older player records without metadata stay four letters.
initRanks:
  lda.l READY
  cmp.w #$5201
  bne @init
  rts
@init:
  ldx.w #598
  lda.w #$ffff
@clear:
  sta.l RANKS,x
  dex
  dex
  bpl @clear
  phb
  phk
  plb
  ldy.w #0
@seed:
  lda.w seedData,y
  tax
  .repeat 4 index i
    lda.l $b36007+2*i,x
    cmp.w seedData+4+2*i,y
    bne @next
  .endr
  lda.w seedData+2,y
  tax
  sep #$20
  lda.w seedData+12,y
  sta.l RANKS+2,x
  rep #$20
@next:
  tya
  clc
  adc.w #13
  tay
  cmp.w #286
  bcc @seed
  plb
  lda.w #$5201
  sta.l READY
  rts

; Convert a byte offset from $B3:6007 into a metadata offset.
; Return X = entry, Y = first byte of that board. Reject misaligned pointers.
rankIndex:
  ldy.w #0
@board:
  cmp.w #801
  bcc @slot
  sbc.w #801
  pha
  tya
  clc
  adc.w #60
  tay
  pla
  cpy.w #600
  bcs @bad
  bra @board
@slot:
  cmp.w #800
  bcs @bad
  tyx
@row:
  cmp.w #40
  bcc @tail
  sbc.w #40
  inx
  inx
  inx
  bra @row
@tail:
  cmp.w #0
  bne @bad
  sec
  rts
@bad:
  clc
  rts

; Entry from $C6:309E. X is the selected record offset, Y the 1-based
; rank. The native code moves the 40-byte records and updates its checksum.
insertRank:
  php
  rep #$30
  pha
  phx
  phy
  jsr initRanks
  lda.l $7ed60d
  jsr rankIndex
  bcc @done
  phx
  tya
  clc
  adc.w #57
  tax
@shift:
  rep #$20
  txa
  cmp.b 1,s
  beq @write
  lda.l RANKS-3,x
  sta.l RANKS,x
  sep #$20
  lda.l RANKS-1,x
  sta.l RANKS+2,x
  dex
  dex
  dex
  bra @shift
@write:
  plx
  jsr validName
  bcc @short
  lda.l NAME
  cmp.l $7ed614
  bne @short
  lda.l NAME+2
  cmp.l $7ed616
  bne @short
  lda.l NAME+4
  bra @store
@short:
  lda.w #$ffff
@store:
  sta.l RANKS,x
  sep #$20
  lda.b #1
  sta.l RANKS+2,x
  rep #$20
@done:
  ply
  plx
  pla
  plp
  cpy.w #20
  beq @last
  jml $c630a3
@last:
  jml $c630c1

; Replace JSR $BF66 / LDX $D4 at $C4:BA7F. Preserve other string pointers.
printName:
  ldx.b $dd
  lda.b $df,x
  sta.b $02
  lda.b $e0,x
  sta.b $03
  inx
  inx
  inx
  stx.b $dd
  phy
  lda.b $04
  and.w #$ff
  cmp.w #$b3
  bne @done
  lda.b $02
  cmp.w #$6007
  bcc @done
  cmp.w #$7f50
  bcs @done
  jsr initRanks
  lda.b $02
  sec
  sbc.w #$6007
  jsr rankIndex
  bcc @done
  lda.l RANKS+2,x
  and.w #255
  cmp.w #1
  beq @player
  cmp.w #$80
  bcc @done
  cmp.w #$96
  bcs @done
  and.w #$1f
  asl a
  asl a
  asl a
  asl a
  clc
  adc.w #presetNames
  sta.b $02
  sep #$20
  lda.b #$57
  sta.b $04
  rep #$20
  lda.w #16
  sta.b $00
@done:
  ply
  ldx.b $d4
  rtl
@player:
  lda.l RANKS,x
  sta.l BUFFER+4
  ldx.b $02
  lda.l $b30000,x
  sta.l BUFFER
  lda.l $b30002,x
  sta.l BUFFER+2
  lda.w #$6370
  sta.b $02
  sep #$20
  lda.b #$b6
  sta.b $04
  rep #$20
  lda.w #6
  sta.b $00
  bra @done

glyphShift:
  lda.b #8
  sec
  sbc.l $7ed651
  rtl

seedData:
  .incbin "seeds.bin"
presetNames:
  .incbin "names.bin"
codeEnd:
