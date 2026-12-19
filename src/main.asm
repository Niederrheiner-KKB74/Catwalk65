.cpu _45gs02
// Ami - Heimweg. Native MEGA65 PAL
#import "../build/gen/stage2.inc"
.const ATLAS = $40000
.const CACHE_COLS = 48
.const FONT = $58000
.const FISH = $58f80
.const WORLD = $59000
.const PROJ_BYTES = CACHE_COLS*4
// Stage 2i. One collision byte per 16 x 16 pixel metatile.
.const COLLISION = $8500
.const SCRATCH = $7c00
.const LOADER = $3b00
.const SCREEN = $4000
.const PAGE = $5600
.const PITCH = 96*2
.const BACKDROP = $5a800
// The first sky directory page ends in two zero glyphs. The second
// stays transparent even when a vertical offset reads into the first.
.const BLANK = (BACKDROP+$c0)>>6
.const AMI_BASE = $12000
.const BUFFER_ROWS = 29
.const CAMERA_BOTTOM = (CW_ROWS-25)*8
.const GROUND = CAMERA_BOTTOM+176
.const GUARD = 3
.const STREET_SLOT = 45
.const VISIBLE = SCREEN
.const BIAS = 7
.const PAL_TOP = 88
.const HUD = VISIBLE+2
.const ROW_BYTES = CW_COLS*2
.const HUD_WRAP = VISIBLE+PITCH
.const PAGE_BYTES = BUFFER_ROWS*PITCH
.const CAMERA_MAX = CW_COLS*8-320
.const FONT_HI = FONT >> 14
.if (CW_ROOMS != 8 || CW_COLS != 512 || CW_ROWS != 96 || CW_LEN_MAP != 48*ROW_BYTES || CW_LEN_LOW != CW_LEN_MAP) { .error "Invalid street geometry" }
.if (CW_LEN_GFX < 64*64 || ((CW_LEN_GFX | CW_LEN_GFX2 | CW_LEN_GFX3) & 63) != 0) { .error "Invalid tile banks" }
.if (SCREEN+PAGE_BYTES > PAGE || PAGE+PAGE_BYTES > $6c00 || SCRATCH+576 > $8000 || (SCRATCH & 255) != 0) { .error "Buffers overlap" }
.if (PITCH != 192 || PAGE-SCREEN != $1600 || GUARD != 3 || BUFFER_ROWS < 29 || $6c00+4*1024 > SCRATCH) { .error "Check actor stride and guards" }
*=$2001
.word end
.word 10
.byte $9e
.text "8448"
.byte 0
end: .word 0
*=$2100
start:
 // KERNAL disk access must finish before the game takes over IRQs and the CIA.
 cld
 jsr load_stage2
 bcc game_start
 rts
game_start:
 sei
 cld
 lda #$47
 sta $d02f
 lda #$53
 sta $d02f
 jsr system_save
 lda $d05d
 and #$7f
 sta $d05d
 sta $d05d
 lda #0
 sta $d011
 sta $d015
 sta $d020
 sta $d021
 sta $d070
 sta $d059
 sta $d060
 sta $d062
 sta $d063
 sta $d064
 sta $d05d
 sta $d049
 sta $d04d
 sta $d04f
 sta $d702
 sta $d704
 lda $d030
 and #$fe
 ora #4
 sta $d030
 lda #$40
 sta $d031
 lda #8
 sta $d016
 lda #$45
 sta $d054
 lda $d07a
 and #$ef
 sta $d07a
 lda #<VISIBLE
 sta $d060
 lda #>VISIBLE
 sta $d061
 lda #$20
 sta $d065
 lda #PITCH
 sta $d058
 lda #(80-2*BIAS)
 sta $d04c
 lda #80
 sta $d05c
 lda #(PITCH/2)
 sta $d05e
 lda $d051
 and #$3f                 // RRB double buffering, no extra raster repeat
 sta $d051
 lda #25
 sta $d07b
 lda #120
 sta $d05a
 lda #1
 sta $d05b
 sta $d04b
 lda #PAL_TOP
 sta $d048
 sta $d04e                // Display off. preparePage sets the phase before DEN.
 lda #232
 sta $d04a
 ldx #47
!:
 lda palette,x
 sta $d100,x
 lda palette+48,x
 sta $d200,x
 lda palette+96,x
 sta $d300,x
 dex
 bpl !-
 lda #>clear
 sta $d701
 lda #<clear
 sta $d705
 lda #>hudColorJob
 sta $d701
 lda #<hudColorJob
 sta $d705
 // Initialise every row to the padded transparent glyph.
 ldx #0
!blank:
 lda rowLo,x
 sta $fa
 clc
 lda rowHi,x
 adc #>(PAGE-SCREEN)
 sta $fb
 ldy #0
!cell:
 lda #<BLANK
 sta ($fa),y
 iny
 lda #>BLANK
 sta ($fa),y
 iny
 cpy #PITCH
 bne !cell-
 inx
 cpx #BUFFER_ROWS
 bne !blank-
 lda #$c0
 sta $dc02
 lda #$80
 sta $dc00
 lda #15
 sta $d418
 lda #$08
 sta $d405
 lda #$84
 sta $d406
 jsr initAmi
 jsr initCache
 jsr initDepth
 jsr reset
 lda #0
 sta state
 sta keys
 sta last
 sta edge
 sta timer
 sta sound
 sta resumeDisplay
 jsr render
 lda #$1b
 sta $d011
loop:
 lda $d012
 cmp #248
 bne loop
!:
 lda $d012
 cmp #248
 beq !-
 jsr poll_exit
 bcc !+
 jmp exit_to_basic
!:
 lda $dc00
 eor #255
 and #31
 sta keys
 lda $d419
 jsr potMask
 eor potIdle
 ora keys
 sta keys
 jsr palFrame
 jsr render
 lda resumeDisplay
 beq loop
 sta $d011
 lda #0
 sta resumeDisplay
 jmp loop
reset:
 lda #3
 sta hp
 lda #0
 sta room
 sta score
 sta hurt
 sta face
 sta vy
 sta landing
 sta attack
 sta worldX
 sta worldX+1
 sta prevX
 sta prevX+1
 sta pan
 sta jumping
 sta strideTick
 sta phase
 sta camera
 sta camera+1
 lda #>CAMERA_BOTTOM
 sta cameraY+1
 lda #<CAMERA_BOTTOM
 sta cameraY
 lda #0
 ldx #(CW_ROOMS-1)
!clearFish:
 sta got,x
 dex
 bpl !clearFish-
 lda #$ff
 sta cached
 sta cached+1
 sta cachedY
 ldx #(2*CW_ROOMS-1)
!initPair:
 lda ratStart,x
 sta rats,x
 lda ratStartHi,x
 sta ratHi,x
 txa
 and #1
 bne !right+
 lda #$ff
!right:
 sta dir,x
 dex
 bpl !initPair-
 lda #1
 sta state
 sta grounded
 lda #<GROUND
 sta feet
 lda #>GROUND
 sta feet+1
 rts
#import "pace.asm"

tick:
 // Honour a one-frame direction tap unless a newer direction is held.
 lda keys
 and #12
 bne !+
 lda edge
 and #12
 ora keys
 sta keys
!:
 jsr update
 lda #0
 sta edge
 jsr updateStride
 jmp follow
update:
 inc timer
 lda state
 cmp #1
 beq play
 lda edge
 and #16
 beq !+
 // A restart from far away can replace all 48 columns at once.
 // Hide the old playfield until the new page and actors are complete.
 lda state
 beq !title+
 lda #0
 sta $d011
 lda #$1b
 sta resumeDisplay
!title:
 jsr reset
!:
 rts
play:
 lda worldX
 sta prevX
 lda worldX+1
 sta prevX+1
 lda landing
 beq !+
 dec landing
!:
 lda hurt
 beq !+
 dec hurt
!:
 lda attack
 beq !+
 dec attack
!:
 lda edge
 and #16
 beq !+
 lda #11
 sta attack
 lda #10
 jsr beep
!:
 lda edge
 and #33
 beq !+
 lda grounded
 beq !+
 lda #1
 sta jumping
 lda #$f5
 sta vy
 lda #26
 jsr beep
!:
#import "world.asm"

beep:
 sta $d401
 lda #$10
 sta $d404
 lda #$11
 sta $d404
 lda #6
 sta sound
 rts
#import "scroll.asm"
#import "parallax.asm"

render:
 jsr preparePage
 jsr depthPage
 // Restore full character words, including both bytes under previous actors.
 lda #>pageJob
 sta $d701
 lda #<pageJob
 sta $d705
 // The display origin is fixed seven logical pixels before the border.
 lda #BIAS
 sta VISIBLE
 sta HUD_WRAP
 ldx fineY
 lda hudShift,x
 sta VISIBLE+1
 sta HUD_WRAP+1
 // Tall houses can pass behind the HUD on any scanline.
 lda streetMask,x
 sta maskData+1
 CacheRun(maskJob)
 ldx state
 lda msgLo,x
 sta readMsg+1
 lda msgHi,x
 sta readMsg+2
 ldx #39
 ldy #78
readMsg:
 lda $ffff,x
 sta HUD,y
 lda #FONT_HI
 sta HUD+1,y
 dey
 dey
 dex
 bpl readMsg
 lda state
 cmp #1
 bne showFish
 ldx hp
 beq !+
 lda #HEART
 ldy #16
!hearts:
 sta HUD,y
 iny
 iny
 dex
 bne !hearts-
!:
 ldx score
 lda msg4,x
 sta HUD+36
 ldx room
 lda msg4+1,x
 sta HUD+66
showFish:
 // Stage 2i2. Even text cells wrap to their following sky guard.
 // A space uses $1601 on both rows. Its preceding cell is solid sky
 // at $1600, never the changing street cache at $15ff.
 ldx #78
!wrap:
 lda HUD,x
 ora #1
 sta HUD_WRAP+2,x
 lda #FONT_HI
 sta HUD_WRAP+3,x
 dex
 dex
 bpl !wrap-
 lda firstSection
 sta section
 jsr drawSection
 inc section
 lda section
 cmp #CW_ROOMS
 bcs !ami+
 jsr drawSection
!ami:
 jsr streetTokens
 jmp drawAmi

 // Keep the remaining engine and state at their Stage 2i1 addresses.
 .byte 0
#import "ami_motion.asm"
dst: .byte $6c,$70,$74,$78
address:
 lda yy
 lsr
 lsr
 lsr
 tax
 lda xx
 lsr
 and #$fe
 clc
 adc #(2*(STREET_SLOT-GUARD))
 clc
 adc rowLo,x
 sta $fa
 lda rowHi,x
 adc #0
 sta $fb
 rts
// Compose a 4 by 4 block of FCM tiles, preserving the pixels under transparent rat pixels.
actor:
 tax
 lda frameLo,x
 sta src
 lda frameHi,x
 sta src+1
 lda #>job
 sta $d701
 lda #<job
 sta $d705
 jsr address
 lda base
 sta tileDst+1
 asl
 asl
 sta number
 lda #0
 sta tileDst
 sta cell
copy:
 // Physical byte address = FCM word << 6. A previous actor in bank 0
 // can already be in this cell, so read the actual screen, not the map.
 ldx cell
 // The 192-byte stride wraps the low offset at rows two and three.
 cpx #8
 beq !carry+
 cpx #12
 bne !+
!carry:
 inc $fb
!:
 ldy offsets,x
 lda ($fa),y
 sta tileSrc+1
 ror
 ror
 ror
 and #$c0
 sta tileSrc
 lda number
 sta ($fa),y
 inc number
 iny
 lda ($fa),y
 lsr
 ror tileSrc+1
 lsr
 ror tileSrc+1
 sta tileSrc+2
 lda #1                         // $6c00-$7bff = FCM $01b0-$01ef
 sta ($fa),y
 lda #>tileJob
 sta $d701
 lda #<tileJob
 sta $d705
 clc
 lda tileDst
 adc #64
 sta tileDst
 bcc !+
 inc tileDst+1
!:
 inc cell
 lda cell
 cmp #16
 bne copy
 lda xx
 and #3
 asl
 sta shift
 lda yy
 and #7
 sta line
 clc
 adc #24
 sta limit
 lda #0
 sta pixel+1
 lda #>SCRATCH
 sta pixel+2
scan:
 ldx line
 txa
 lsr
 lsr
 lsr
 clc
 adc base
 sta paint+2
 txa
 and #7
 asl
 asl
 asl
 sta paint+1
 ldx shift
 ldy #0
pixel:
 lda SCRATCH,y
 beq !+
 sty temp
 ldy column,x
paint:
 sta $ffff,y
 ldy temp
!:
 inx
 iny
 cpy #24
 bne pixel
 clc
 lda pixel+1
 adc #24
 sta pixel+1
 bcc !+
 inc pixel+2
!:
 inc line
 lda line
 cmp limit
 bne scan
 rts
clear:
 .byte $80,0,$81,$ff,$0a,0,3
 .word PAGE_BYTES,0
 .byte 0
 .word $2000
 .byte 8
 .word 0
hudColorJob:
 // Same H320 GOTOX encoding as WorldFight65 Stage 10.
 // Colour RAM starts exactly at the visible pointer.
 .byte $80,0,$81,$ff,$0a,0,3
 .word 1,$90
 .byte 0
 .word $2000
 .byte 8
 .word 0
hudShift: .fill 8,$10+i*32
streetMask: .byte $ff,$fe,$fc,$f8,$f0,$e0,$c0,$80
maskData: .byte $98,0
maskJob:
 .byte $80,0,$81,$ff,$0a,0,0
 .word 2,maskData
 .byte 0
 .word $2000+PITCH+2*(STREET_SLOT-1)
 .byte 8
 .word 0
mapJob:
 .byte $0a,0,0
mapCount: .word 82
mapSrc: .word 0
 .byte WORLD >> 16
mapDst: .word 0
 .byte 0
 .word 0
pageJob:
 .byte $0a,0,0
 .word PAGE_BYTES,PAGE
 .byte 0
 .word SCREEN
 .byte 0
 .word 0
tileJob:
 .byte $0a,0,0
 .word 64
tileSrc: .word 0
 .byte 0
tileDst: .word 0
 .byte 0
 .word 0
job:
 .byte $0a,0,0
 .word 576
src: .word 0
 .byte 0
 .word SCRATCH
 .byte 0
 .word 0
#import "../build/gen/hud.asm"
#import "tile_cache.asm"
#import "ami_rrb.asm"
#import "exit.asm"
msgLo: .byte <msg0,<msg1,<msg2,<msg3
msgHi: .byte >msg0,>msg1,>msg2,>msg3
frameLo: .byte <$8000,<($8000+576)
frameHi: .byte >$8000,>($8000+576)
offsets: .fill 16,<(floor(i/4)*PITCH+mod(i,4)*2)
rowLo: .fill BUFFER_ROWS,<(SCREEN+i*PITCH)
rowHi: .fill BUFFER_ROWS,>(SCREEN+i*PITCH)
column: .fill 32,floor(i/8)*64+mod(i,8)
palette: .import binary "../build/gen/palette.bin"
.if (*-palette!=3*EXIT_COLOURS) { .error "Unexpected palette size" }

resumeDisplay: .byte 0
state: .byte 0
room: .byte 0
hp: .byte 0
score: .byte 0
got: .fill CW_ROOMS,0
worldX: .word 0
worldY:
feet: .word 0
old: .word 0
vy: .byte 0
grounded: .byte 0
prevX: .word 0
landing: .byte 0
face: .byte 0
attack: .byte 0
hurt: .byte 0
keys: .byte 0
edge: .byte 0
last: .byte 0
timer: .byte 0
sound: .byte 0
delta: .byte 0
pair: .byte 0
rats: .fill 2*CW_ROOMS,0
ratHi: .fill 2*CW_ROOMS,0
dir: .fill 2*CW_ROOMS,0
xx: .byte 0
yy: .byte 0
base: .byte 0
index: .byte 0
number: .byte 0
cell: .byte 0
shift: .byte 0
line: .byte 0
limit: .byte 0
temp: .byte 0

// Stage 2i1. Keep the existing POTX threshold. Controllers can put
// either level on the line at rest. Learn it on the title screen,
// including the fire 1 start frame, then keep it across round restarts.
// XOR before sampleInput so keys bit 5 always means pressed.
potMask:
 cmp #64
 lda #0
 bcc !+
 lda #32
!:
 ldx state
 bne !+
 sta potIdle
!:
 rts
potIdle: .byte 0

.if (*>LOADER) { .error "Engine overlaps loader" }
*=LOADER
#import "stage2_loader.asm"
