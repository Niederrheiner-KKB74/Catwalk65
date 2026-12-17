.cpu _45gs02
// Ami - Heimweg. Native MEGA65 PAL
#import "../build/gen/stage2.inc"
.const ATLAS = $40000
.const CACHE_COLS = 48
.const FONT = $58000
.const FISH = $58800
.const WORLD = $59000
.const PROJ_BYTES = CACHE_COLS*4
// Keep room-local physics in two-pixel units. The camera uses full pixels.
.const SCREEN = $4000
.const PAGE = $5500
.const PITCH = 90*2
.const BUFFER_ROWS = 29
.const CAMERA_BOTTOM = (CW_ROWS-25)*8
.const GROUND = CAMERA_BOTTOM+176
.const GUARD = 3
.const VISIBLE = SCREEN+GUARD*2
.const HUD = VISIBLE+2
.const ROW_BYTES = CW_ROOMS*80
.const HUD_WRAP = VISIBLE+PITCH+45*2
.const WRAP_COLOR = $2000+PITCH+45*2
.const PAGE_BYTES = BUFFER_ROWS*PITCH
.const CAMERA_MAX = (CW_ROOMS-1)*320
.const FONT_HI = FONT >> 14
.if (CW_ROOMS < 2 || CW_ROOMS > 9 || CW_ROWS != 33 || CW_LEN_MAP != CW_ROWS*ROW_BYTES) { .error "Invalid street geometry" }
.if (CW_LEN_GFX > $ffff || (CW_LEN_GFX & 63) != 0 || CW_LEN_GFX <= $4000) { .error "Expected 257..1023 FCM tiles" }
.if (SCREEN+PAGE_BYTES > PAGE || PAGE+PAGE_BYTES > $6c00 || $3c00+576 > SCREEN) { .error "Buffers overlap" }
.if (PITCH != 180 || GUARD != 3 || BUFFER_ROWS < 29 || $6c00+5*1024 > $8000) { .error "Check actor stride and guards" }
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
 lda #80
 sta $d04c
 sta $d05c
 lda #86
 sta $d05e
 lda $d051
 and #$7f
 sta $d051
 lda #25
 sta $d07b
 lda #120
 sta $d05a
 lda #1
 sta $d05b
 sta $d04b
 lda #88
 sta $d048
 sta $d04e
 lda #232
 sta $d04a
 ldx #31
!:
 lda palette,x
 sta $d100,x
 lda palette+32,x
 sta $d200,x
 lda palette+64,x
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
 // Seed the 48 map and guard cells with the blank FCM glyph.
 // The remaining cells are mono padding except for the second HUD span.
 ldx #0
!blank:
 lda #0
 .for(var i=0;i<BUFFER_ROWS;i++){
 sta PAGE+PITCH*i,x
 sta PAGE+PITCH*i+90,x
 }
 inx
 cpx #90
 beq !+
 jmp !blank-
!:
 ldx #1
 lda #FONT_HI
!glyph:
 .for(var i=0;i<BUFFER_ROWS;i++){
 sta PAGE+PITCH*i,x
 }
 inx
 inx
 cpx #97
 bne !glyph-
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
 jsr initCache
 jsr reset
 lda #0
 sta state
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
 lda $dc00
 eor #255
 and #31
 sta keys
 lda $d419
 cmp #64
 bcs !+
 lda keys
 ora #32
 sta keys
!:
 jsr tick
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
 sta rx
 sta prevX
 sta camera
 sta camera+1
 lda #CAMERA_BOTTOM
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
 ldx #(2*CW_ROOMS-2)
!initPair:
 lda #60
 sta rats,x
 lda #112
 sta rats+1,x
 lda #$ff
 sta dir,x
 lda #1
 sta dir+1,x
 dex
 dex
 bpl !initPair-
 lda #1
 sta state
 sta grounded
 lda #GROUND
 sta feet
 rts
tick:
 jsr update
 jmp follow
update:
 inc timer
 lda sound
 beq !+
 dec sound
 bne !+
 lda #$10
 sta $d404
!:
 lda last
 eor #255
 and keys
 sta edge
 lda keys
 sta last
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
 lda rx
 sta prevX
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
 lda #$f5
 sta vy
 lda #26
 jsr beep
!:
 lda keys
 and #4
 beq !right+
 lda #5
 sta face
 lda rx
 bne !left+
 lda room
 beq !right+
 dec room
 lda #160
 sta rx
!left:
 dec rx
!right:
 lda keys
 and #8
 beq vertical
 lda #0
 sta face
 inc rx
 ldx room
 cpx #(CW_ROOMS-1)
 beq !door+
 lda rx
 cmp #160
 bcc vertical
 inc room
 lda #0
 sta rx
 jmp vertical
!door:
 lda rx
 cmp #136
 bcc vertical
 lda feet
 cmp #GROUND
 beq !win+
 dec rx
 jmp vertical
!win:
 lda #2
 sta state
 lda #60
 jmp beep
vertical:
 lda #0
 sta grounded
 lda feet
 sta old
 clc
 adc vy
 sta feet
 lda vy
 bmi gravity
 // A long drop can cross 255 on the same tick it reaches the pavement.
 bcs !pavement+
 lda feet
 cmp #GROUND
 bcc platforms
!pavement:
 lda #GROUND
 bne land
platforms:
 lda room
 asl
 asl
 tax
 ldy #4
!check:
 lda rx
 clc
 adc #6
 cmp lefts,x
 bcc !next+
 cmp rights,x
 bcs !next+
 lda tops,x
 cmp old
 bcc !next+
 cmp feet
 bcc land
 beq land
!next:
 inx
 dey
 bne !check-
gravity:
 inc vy
 jmp collect
land:
 sta feet
 lda vy
 cmp #3
 bcc !+
 lda #4
 sta landing
!:

 lda #0
 sta vy
 inc grounded
collect:
 ldx room
 lda got,x
 bne enemies
 lda rx
 sec
 sbc fishX,x
 clc
 adc #9
 cmp #15
 bcs enemies
 lda feet
 sec
 sbc fishY,x
 cmp #30
 bcs enemies
 inc score
 inc got,x
 lda #48
 jsr beep
enemies:
 lda feet
 cmp #GROUND
 bne safe
 lda hurt
 bne safe
 ldx room
 lda rx
 sec
 sbc water,x
 cmp #12
 bcs safe
 jsr damage
safe:
 // All patrols have a persistent slot. Bounds keep each rat far enough
 // from a seam that only the local pair can touch Ami.
 lda timer
 and #1
 bne !local+
 ldx #(2*CW_ROOMS-1)
!patrol:
 lda rats,x
 bmi !skip+
 clc
 adc dir,x
 sta rats,x
 cmp minX,x
 bne !max+
 lda #1
 sta dir,x
!max:
 lda rats,x
 cmp maxX,x
 bne !skip+
 lda #255
 sta dir,x
!skip:
 dex
 bpl !patrol-
!local:
 lda room
 asl
 sta pair
 tax
 inx
enemy:
 lda rats,x
 bmi next
collide:
 lda feet
 cmp #(GROUND-12)
 bcc next
 lda rats,x
 sec
 sbc rx
 sta delta
 lda attack
 beq contact
 lda delta
 ldy face
 beq !+
 eor #255
 clc
 adc #1
!:
 clc
 adc #3
 cmp #17
 bcs contact
 lda #255
 sta rats,x
 lda #6
 jsr beep
 jmp next
contact:
 lda hurt
 bne next
 lda delta
 clc
 adc #7
 cmp #15
 bcs next
 jsr damage
 jmp next
damage:
 lda #90
 sta hurt
 lda #3
 jsr beep
 dec hp
 bne survive
 lda #3
 sta state
survive:
 rts
next:
 cpx pair
 beq !+
 dex
 jmp enemy
!:
 rts
beep:
 sta $d401
 lda #$10
 sta $d404
 lda #$11
 sta $d404
 lda #6
 sta sound
 rts
minX: .fill CW_ROOMS*2,25+59*mod(i,2)
maxX: .fill CW_ROOMS*2,72+54*mod(i,2)

#import "scroll.asm"

render:
 jsr preparePage
 // Restore full character words, including both bytes under previous actors.
 lda #>pageJob
 sta $d701
 lda #<pageJob
 sta $d705
 // Keep the text at (0,0) as both fine offsets move the map.
 lda camera
 and #7
 sta VISIBLE
 sta HUD_WRAP
 ldx fineY
 lda hudShift,x
 sta VISIBLE+1
 sta HUD_WRAP+1
 lda hudBits,x
 sta hudMask+1
 lda #>hudMaskJob
 sta $d701
 lda #<hudMaskJob
 sta $d705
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
 // On the next row, read the tail of each preceding glyph. The mask
 // enables only the scanlines above the street, even when fy is zero.
 ldx #78
!wrap:
 lda HUD,x
 clc
 adc #1
 sta HUD_WRAP+2,x
 lda #FONT_HI
 sta HUD_WRAP+3,x
 dex
 dex
 bpl !wrap-
 lda firstSection
 sta section
 sec
 lda #12
 sbc trim
 sta origin
 lda #0
 sbc #0
 sta origin+1
 jsr drawSection
 inc section
 lda section
 cmp #CW_ROOMS
 bcs !ami+
 clc
 lda origin
 adc #160
 sta origin
 lda origin+1
 adc #0
 sta origin+1
 jsr drawSection
!ami:
 lda hurt
 and #4
 bne done
 // Two-pixel steps relative to the padded screen.
 ldx room
 lda roomLo,x
 clc
 adc rx
 sec
 sbc coarseX
 clc
 adc #12
 sta xx
 // The upper ledge and camera bounds keep the full pose below the HUD.
 lda feet
 sec
 sbc coarseY
 sbc #24
 sta yy
 lda #$7c
 sta base
 jsr choosePose
 jsr actor
done:
 rts

// 0..4 and 5..9 are the original banks. 10..14 and 15..19 are new.
choosePose:
 lda grounded
 beq inAir
 lda #3
 ldx attack
 bne !pose+
 lda #14
 ldx landing
 bne !pose+
 lda keys
 and #12
 beq !pose+
 lda timer
 lsr
 lsr
 and #1
!pose:
 clc
 adc face
 rts
inAir:
 // vy is already advanced. Show the tucked pose for deltas -2..+2.
 lda vy
 clc
 adc #1
 cmp #5
 bcc crest
 ldx #10
 lda vy
 bmi !+
 ldx #12
!:
 lda rx
 cmp prevX
 bne !+
 inx
!:
 txa
 clc
 adc face
 rts
crest:
 lda rx
 cmp prevX
 bne !+
 lda #20
 ldx face
 beq !return+
 lda #21
!return:
 rts
!:
 lda #2
 clc
 adc face
 rts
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
 adc rowLo,x
 sta $fa
 lda rowHi,x
 adc #0
 sta $fb
 rts
// Compose a 4 by 4 block of FCM tiles, preserving the pixels under transparent fur.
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
 // Airborne attacks keep the body angle. Stamp claws on Ami's scratch copy.
 lda base
 cmp #$7c
 bne !plain+
 lda grounded
 bne !plain+
 lda attack
 beq !plain+
 ldx #21
 ldy face
 beq !+
 ldx #2
!:
 lda #8
 sta $3c00+10*24,x
 sta $3c00+13*24,x
 sta $3c00+16*24,x
 // Centre of the three-pixel arc, column 22 or 1.
 inx
 cpy #0
 beq !+
 dex
 dex
!:
 sta $3c00+11*24,x
 sta $3c00+14*24,x
 sta $3c00+17*24,x
 inx
 cpy #0
 beq !+
 dex
 dex
!:
 sta $3c00+12*24,x
 sta $3c00+15*24,x
 sta $3c00+18*24,x
!plain:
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
 // The 180-byte stride wraps the low offset at rows two and three.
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
 lda #1                         // $6c00-$7fff = FCM $01b0-$01ff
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
 lda #$3c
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
 lda $3c00,y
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
hudMaskJob:
 // Update only the row mask and GOTOX attribute of the second span.
 .byte $80,0,$81,$ff,$0a,0,0
 .word 2,hudMask
 .byte 0
 .word WRAP_COLOR
 .byte 8
 .word 0
hudMask: .byte $98,0
hudShift: .fill 8,$10+i*32
hudBits: .byte 0,1,3,7,15,31,63,127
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
 .word $3c00
 .byte 0
 .word 0
#import "../build/gen/hud.asm"
#import "tile_cache.asm"
msgLo: .byte <msg0,<msg1,<msg2,<msg3
msgHi: .byte >msg0,>msg1,>msg2,>msg3
frameLo: .fill 10,<($8000+i*576)
 .fill 10,<($a800+i*576)
 .byte <tuck,<(tuck+576)
frameHi: .fill 10,>($8000+i*576)
 .fill 10,>($a800+i*576)
 .byte >tuck,>(tuck+576)
roomLo: .fill CW_ROOMS,<(i*160)
roomHi: .fill CW_ROOMS,>(i*160)
offsets: .fill 16,<(floor(i/4)*PITCH+mod(i,4)*2)
rowLo: .fill BUFFER_ROWS,<(SCREEN+i*PITCH)
rowHi: .fill BUFFER_ROWS,>(SCREEN+i*PITCH)
column: .fill 32,floor(i/8)*64+mod(i,8)
palette: .import binary "../build/gen/palette.bin"

resumeDisplay: .byte 0
state: .byte 0
room: .byte 0
hp: .byte 0
score: .byte 0
got: .fill CW_ROOMS,0
rx: .byte 0
feet: .byte 0
old: .byte 0
vy: .byte 0
grounded: .byte 0
prevX: .byte 0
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
tuck: .import binary "../build/gen/tuck.bin"
.if (*-tuck!=1152) { .error "Expected two tuck poses" }
.if (*>$3700) { .error "code overflow" }
// Startup loader. Leave a full page for its buffer at $3c00.
*=$3700
#import "stage2_loader.asm"
