; Mesen-only reset entry for a disposable ROM copy. No OS, NMI, or game
; loop. Supply each score to the v2.48 native sort, move and checksum code.
.memorymap
  defaultslot 0
  slotsize $1000
  slot 0 $9000
.endme
.rombankmap
  bankstotal 1
  banksize $1000
  banks 1
.endro
.65816
.bank 0 slot 0
.org 0
  sei
  clc
  xce
  cld
  rep #$30
  ldx.w #$1eee
  txs
  lda.w #0
  tcd
  ldx.w #$2c
@clear:
  sta.l $7ed614,x
  dex
  dex
  bpl @clear
  ldx.w #0
@next:
  lda.l $579800,x
  cmp.w #$ffff
  beq @finished
  sta.b $00
  lda.l $579802,x
  sta.l $7ed61c
  lda.l $579804,x
  sta.l $7ed614
  sta.l $b66360
  lda.l $579806,x
  sta.l $7ed616
  sta.l $b66362
  lda.l $579808,x
  sta.l $b66364
  lda.w #$4e01
  sta.l $b66366
  phx
  jsl $570000+insert
  plx
  txa
  clc
  adc.w #10
  tax
  bra @next
@finished:
  jml $5797f0
insert:
  php
  sep #$20
  lda.b #1          ; skip the post-score UI when the native routine returns
  pha
  rep #$30
  jml $c6301e
.org $7f0
done:
  bra done
