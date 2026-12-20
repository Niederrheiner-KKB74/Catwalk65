// Stage 4d7. Composite one transparent 8x8 stamp at a time onto
// a COPY of the visible glyph. The page and cache stay immutable.
.const SCENE_START = FOE_SOURCE+71*512
.const SCENE_BUFFER = $55800
.const LIST = $9e00
.if (ATLAS+CACHE_COLS*2048 > SCENE_BUFFER || SCENE_BUFFER+64*64 > LOOT) { .error "Ambience buffer overlap" }
.if (LIST < $9e00 || LIST+192 > PAGE) { .error "Ambience scratch overlap" }
birdTime: .byte 0,0
sceneSlot: .byte 0
sceneSite: .byte 0
scenePart: .byte 0
sceneLeft: .word 0
sceneDx: .byte 0
sceneDy: .byte 0
listJob: FromAttic(SCENE_START,LIST,64)
stampJob: FromAttic(SCENE_START,LIST+64,64)
underJob:
 .byte $0a,0,0
 .word 64
underSrc: .word 0
 .byte 0
 .word LIST+128
 .byte 0
 .word 0
sceneJob:
 .byte $0a,0,0
 .word 64,LIST+128
 .byte 0
sceneDest: .word SCENE_BUFFER & $ffff
 .byte SCENE_BUFFER>>16
 .word 0

// Each bench has its own pair. Trigger from either side on the
// pavement or the first canopy, never from a high window.
startleBirds:
 ldx #1
!clock:
 lda birdTime,x
 beq !next+
 cmp #68
 bcs !next+
 inc birdTime,x
!next:
 dex
 bpl !clock-
 lda feet+1
 cmp #2
 bne !done+
 lda feet
 cmp #88
 bcc !done+
 lda worldX+1
 and #7
 cmp #1
 bne !east+
 lda worldX
 cmp #152
 bcc !done+
 bcs !start+
!east:
 cmp #2
 bne !done+
 lda worldX
 cmp #40
 bcs !done+
!start:
 lda worldX+1
 lsr
 lsr
 lsr
 tax
 lda birdTime,x
 bne !done+
 inc birdTime,x
!done:
 rts

drawScene:
 lda byteX+1
 lsr
 sta sceneLeft+1
 lda byteX
 ror
 sta sceneLeft
 lda #0
 sta sceneSlot
 ldx #SCENE_COUNT-1
!site:
 lda sceneLevel,x
 beq !all+
 cmp currentLevel
 bne !next+
!all:
 lda sceneX,x
 sec
 sbc sceneLeft
 sta sceneDx
 lda sceneHigh,x
 sbc sceneLeft+1
 beq !positive+
 cmp #$ff
 bne !next+
 lda sceneDx
 cmp #224
 bcc !next+
 bcs !visible+
!positive:
 lda sceneDx
 cmp #41
 bcs !next+
!visible:
 lda sceneY,x
 sec
 sbc tileY
 sta sceneDy
 cmp #26
 bcc !show+
 cmp #215
 bcc !next+
!show:
 stx sceneSite
 jsr sceneFrame
 ldx sceneSite
!next:
 dex
 bpl !site-
 rts

sceneFrame:
 ldy sceneRate,x
 beq !birds+
 bpl !clock+
 jsr clayFrame
 jmp !frame+
!clock:
 lda timer
!divide:
 lsr
 dey
 bne !divide-
 clc
 adc sceneDelay,x
 and sceneMask,x
 jmp !frame+
!birds:
 ldy sceneHigh,x
 lda birdTime,y
 sec
 sbc sceneDelay,x
 bcs !fly+
 lda #0
!fly:
 lsr
 cmp #31
 bcs !done+
!frame:
 clc
 adc sceneFirst,x
 pha
 lsr
 lsr
 clc
 adc #>SCENE_START
 sta listJob+10
 pla
 ror
 ror
 ror
 and #$c0
 sta listJob+9
 CacheRun(listJob)
 ldx #1
!part:
 cpx LIST
 bcs !done+
 lda LIST,x
 clc
 adc sceneDx
 cmp #41
 bcs !next+
 asl
 clc
 adc #2*STREET_SLOT
 tay
 lda LIST+1,x
 clc
 adc sceneDy
 beq !next+
 cmp #26
 bcs !next+
 stx scenePart
 jsr sceneCell
 ldx scenePart
!next:
 txa
 clc
 adc #4
 tax
 jmp !part-
!done:
 rts

sceneCell:
 // A = physical row, Y = screen byte, X = offset in frame list.
 pha
 lda LIST+2,x
 sta stampJob+9
 lda LIST+3,x
 sta stampJob+10
 CacheRun(stampJob)
 pla
 tax
 lda rowLo,x
 sta $fa
 lda rowHi,x
 sta $fb
 lda ($fa),y
 sta underSrc+1
 ror
 ror
 ror
 and #$c0
 sta underSrc
 lda sceneSlot
 cmp #64
 bcs !done+
 clc
 adc #<(SCENE_BUFFER>>6)
 sta ($fa),y
 iny
 lda ($fa),y
 lsr
 ror underSrc+1
 lsr
 ror underSrc+1
 sta underSrc+2
 lda #>(SCENE_BUFFER>>6)
 sta ($fa),y
 CacheRun(underJob)
 ldx #63
!pixel:
 lda LIST+64,x
 beq !transparent+
 sta LIST+128,x
!transparent:
 dex
 bpl !pixel-
 lda sceneSlot
 lsr
 lsr
 clc
 adc #>SCENE_BUFFER
 sta sceneDest+1
 lda sceneSlot
 ror
 ror
 ror
 and #$c0
 sta sceneDest
 CacheRun(sceneJob)
 inc sceneSlot
!done:
 rts
