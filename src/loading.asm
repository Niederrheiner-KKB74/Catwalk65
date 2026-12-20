// The clean page is idle between games. The loader checks that both
// the WZ history and the collision data stop before PAGE. The game font
// and HUD icons remain pinned in bank 5 during the entire transfer.
.const LOAD_PITCH = 80
.const LOAD_TEXT = PAGE + 11*2
.if (8*256 > PAGE_BYTES || 25*LOAD_PITCH > 8*256) { .error "Load screen overlaps BASIC snapshot" }

showLoading:
 lda #0
 sta $d404
 sta $d418
 // Build off-screen while the last frame is still visible.
 ldx #0
!fill:
 lda #1
 .for (var i=0; i<8; i++) {
 sta PAGE+256*i,x
 }
 inx
 lda #FONT_HI
 .for (var i=0; i<8; i++) {
 sta PAGE+256*i,x
 }
 inx
 bne !fill-
 ldx #35
!text:
 lda loadTitle,x
 sta LOAD_TEXT+9*LOAD_PITCH,x
 lda loadDest,x
 sta LOAD_TEXT+12*LOAD_PITCH,x
 lda loadWait,x
 sta LOAD_TEXT+15*LOAD_PITCH,x
 dex
 bpl !text-
 lda requestedLevel
 cmp #2
 bne !border+
 lda msg4+2
 sta LOAD_TEXT+12*LOAD_PITCH+20
!border:
 lda $d012
 cmp #248
 bne !border-
 lda #0
 sta $d011
 lda #>clear                   // Remove all RRB attributes in game colour RAM.
 sta $d701
 lda #<clear
 sta $d705
 lda #<PAGE
 sta $d060
 lda #>PAGE
 sta $d061
 lda #LOAD_PITCH
 sta $d058
 lda #40
 sta $d05e
 lda #80
 sta $d04c
 lda #(PAL_TOP-1)
 sta $d04e
 lda #$1b
 sta $d011
 rts
