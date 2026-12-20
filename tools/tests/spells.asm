; Mesen-only entry in a disposable copy. Feed the native resolver and
; all four ground checks an item in slot zero, using the six native arrays.
.memorymap
  defaultslot 0
  slotsize $100
  slot 0 $9000
.endme
.rombankmap
  bankstotal 1
  banksize $100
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
  sep #$30
  lda.b #$68
  sta.l $7e8b8c
  lda.b #0
  sta.l $b57e37
  sta.l $7e8c8c
  sta.l $7e8d0c
  sta.l $7e8f0c
  sta.l $7e8f8c
  sta.l $7e8c0c
  sta.l $7e8d8c
  bra start
.org $40
start:
  sep #$30
  stz.b $00
  jsl $c3091f
  lda.b $00
  sta.b $10
  stz.b $01
  jsl $c307c9
  lda.b $06
  sta.b $11
  stz.b $00
  jsl $c30824
  lda.b $00
  sta.b $12
  stz.b $00
  jsl $467540
  lda.b $00
  sta.b $13
  jsl $467140
  sep #$30
  lda.l $b57e38
  sta.b $14
  bra done
.org $90
done:
  bra start
