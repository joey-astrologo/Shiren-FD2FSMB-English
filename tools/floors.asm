; FD2FSMB v2.48. These helpers are called locally with JSR. Assemble
; together, then install the two ranges in their respective CPU banks.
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
.dw bannerTens, bannerEnd, hudFloor, hudEnd, titleCell

; CPU $C5:CCE8. A16 = tens, X16 = position after the units were drawn.
; A quotient of ten means Fei's puzzle 100. Draw 0 then 1 to the left.
.org $7700
bannerTens:
  cmp.w #10
  bne drawDigit
  lda.w #0
  phx
  jsr $cdb0
  plx
  dex
  dex
  dex
  dex
  lda.w #1
drawDigit:
  jmp $cdb0

; CPU $C5:CD0D. X16 is the record offset plus the current cell number.
; A16 is the cell ID, already checked against the $F0 layout commands.
; The caller saved X. Return the graphics pointer with the native flags.
titleCell:
  cpx.w #640
  bcs extraTitles
  asl a
  tax
  lda.l $4d1700,x
  rts
extraTitles:
  asl a
  tax
  lda.l $5ee000,x
  rts
bannerEnd:

; CPU $80:E9AC. A8, X8, DBR = $7F. The ordinary floor field is two
; digits wide. For 100 use the empty column before it for the leading 1.
; Use both halves of the existing HUD digits, palette and priority $36.
.org $7d00
hudFloor:
  lda.w $8e41
  cmp.b #100
  beq puzzle100
  jmp $ea48
puzzle100:
  php
  rep #$20
  lda.w #$36a2
  sta.w $9226
  lda.w #$36b5
  sta.w $9266
  lda.w #$36a1
  sta.w $9228
  sta.w $922a
  lda.w #$36b4
  sta.w $9268
  sta.w $926a
  plp
  rts
hudEnd:
