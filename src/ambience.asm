// Stage 4d7. Composite one transparent 8x8 stamp at a time onto
// a COPY of the visible glyph. The page and cache stay immutable.
.const SCENE_START = FOE_SOURCE+71*512
.const SCENE_BUFFER = $54800
.const LIST = $9e00
.if (ATLAS+CACHE_COLS*2048 > SCENE_BUFFER || SCENE_BUFFER+72*64 > LOOT) { .error "Ambience buffer overlap" }
.if (LIST < $9e00 || LIST+192 > PAGE) { .error "Ambience scratch overlap" }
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

// Four independent flocks per 2048 pixels. The two birds on
// each bench share a clock, but take off twelve ticks apart.
startleBirds:
 ldx #15
!clock:
 lda birdTime,x
 beq !near+
 cmp #144
 bcs !next+
 bcc !run+
!near:
 sec
 lda worldX
 sbc flockX,x
 tay
 lda worldX+1
 sbc flockXHi,x
 bne !next+
 cpy #144
 bcs !next+
 sec
 lda feet
 sbc flockY,x
 tay
 lda feet+1
 sbc flockYHi,x
 bne !next+
 cpy #208
 bcs !next+
!run:
 inc birdTime,x
 // First airborne frame is four ticks after each site's delay.
 ldy birdTime,x
 txa
 and #3
 bne !single+
 cpy #12
 beq !call+
 cpy #24
 beq !call+
 bne !next+
!single:
 cpy #10
 bne !next+
!call:
 jsr requestPigeon
!next:
 dex
 bpl !clock-
 rts

// Four chapter banks at $8350000..$838ffff. Each starts with the
// site directory. Only the lists and their non-empty cells stream in play.
lifeJob: FromAttic($8350000,sceneX,SITE_BYTES)
lifeClock: .word 0
lifeHigh: .byte 0
lifeSeed: .byte 0
// Uneven rest intervals. Entry time and position choose a different
// offset at each site. Neither clock nor seed belongs to the simulation.
lifeRest: .byte 0,0,0,1,0,1,0,0,0,0,1,0,0,0,0,1
drawScene:
 lda byteX+1
 lsr
 sta sceneLeft+1
 lda byteX
 ror
 sta sceneLeft
 lda sceneBase
 sta sceneSlot
 ldx sceneLast
 lda lifeJob+11
!bank:
 sta listJob+11
 sta stampJob+11
!site:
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
 bmi !done+
 cpx #SCENE_COUNT-1
 bne !site-
 lda trailBank
 bne !done+
 // Only the street has a second pass for pigeons, pots and residents.
 lda #3
 bne !bank-
!done:
 rts

// Delay selects the persistent object slot for cartons and bin lids.
// The count runs down from 10, with four ticks at full extension.
lidFrame: .byte 0,1,1,2,2,3,3,3,3,2,1
lifeFrame:
 lda lifeClock+1
 sta lifeHigh
 lda lifeClock
!shift:
 lsr lifeHigh
 ror
 dey
 bne !shift-
 clc
 adc sceneDelay,x
 ldy sceneDelay,x
 bpl !mask+
 // Identify the current group of 64 steps after the position offset.
 // The first two groups always play. Later pauses start and end on
 // loop boundaries, never mid-flight. Hold the final, resting pose.
 tay
 bcc !+
 inc lifeHigh
!:
 asl
 rol lifeHigh
 asl
 rol lifeHigh
 lda lifeHigh
 cmp #4
 bcc !active+
 eor sceneX,x
 eor lifeSeed
 and #15
 tax
 lda lifeRest,x
 ldx sceneSite
 cmp #0
 beq !active+
 lda sceneMask,x
 jmp drawLifeFrame
!active:
 tya
!mask:
 and sceneMask,x
 jmp drawLifeFrame

sceneFrame:
 ldy sceneRate,x
 beq !birds+
 bpl !clock+
 cpy #129
 bcc !pot+
 bne !lid+
 ldy sceneDelay,x
 lda cartonFrame,y
 jmp !frame+
!lid:
 ldy sceneDelay,x
 lda lidTicks,y
 beq !idle+
 tay
 lda lidFrame,y
 jmp !frame+
!idle:
 rts
!pot:
 jsr clayFrame
 jmp !frame+
!clock:
 cpx #SCENE_COUNT
 bcc !original+
 jmp lifeFrame
!original:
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
 ldy sceneMask,x
 lda birdTime,y
 sec
 sbc sceneDelay,x
 bcs !fly+
 lda #0
!fly:
 lsr
 lsr
 cmp #31
 bcs !done+
 cmp #0
 bne !frame+
 tya
 and #3
 beq !frame+
 lda #31
drawLifeFrame:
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
 cmp #72
 bcc !+
 rts
!:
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
 // Scan one column of the 8x8 stamp per iteration. The stamp and
 // the copied background occupy disjoint 64-byte slots. Keep every
 // transparent pixel and save 56 loop branches per composited tile.
 ldx #7
!column:
 .for (var row=0; row<8; row++) {
     lda LIST+64+row*8,x
     beq !transparent+
     sta LIST+128+row*8,x
 !transparent:
 }
 dex
 bpl !column-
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
