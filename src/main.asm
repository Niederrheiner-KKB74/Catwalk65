.cpu _45gs02
// Ami - Heimweg. Native MEGA65 PAL
#import "../build/gen/stage2.inc"
.const ATLAS = $40000
.const WORLD = $50000
.const PAGE = $4000
.const SCREEN = $3000
.const VIEW_BYTES = 40*2
.const ROW_BYTES = CW_ROOMS*VIEW_BYTES
.const PAGE_BYTES = 25*VIEW_BYTES
.const FONT_HI = ATLAS >> 14
.if (CW_ROOMS < 1 || CW_ROOMS > 9 || CW_LEN_MAP != CW_ROOMS*PAGE_BYTES) { .error "Invalid street geometry" }
.if (CW_LEN_GFX > $ffff || (CW_LEN_GFX & 63) != 0 || CW_LEN_GFX <= $4000) { .error "Expected 257..1023 FCM tiles" }
.if (PAGE+PAGE_BYTES > $7400 || SCREEN+PAGE_BYTES > $3c00) { .error "Buffers overlap" }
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
 lda #$30
 sta $d061
 lda #$20
 sta $d065
 lda #80
 sta $d058
 sta $d04c
 lda #40
 sta $d05e
 sta $d05c
 lda #24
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
 jmp loop
reset:
 lda #3
 sta hp
 lda #0
 sta room
 sta score
 sta hurt
 sta face
 lda #1
 sta state
enter:
 // Gather 40 columns from each of the 25 wide world rows, once per entry.
 ldx room
 lda maplo,x
 sta mapSrc
 lda maphi,x
 sta mapSrc+1
 lda #<PAGE
 sta mapDst
 lda #>PAGE
 sta mapDst+1
 ldx #25
!row:
 lda #>mapJob
 sta $d701
 lda #<mapJob
 sta $d705
 clc
 lda mapSrc
 adc #<ROW_BYTES
 sta mapSrc
 lda mapSrc+1
 adc #>ROW_BYTES
 sta mapSrc+1
 clc
 lda mapDst
 adc #VIEW_BYTES
 sta mapDst
 bcc !+
 inc mapDst+1
!:
 dex
 bne !row-
 lda #0
 sta got
 sta vy
 sta landing
 sta attack
 sta rx
 lda #1
 sta grounded
 lda #176
 sta feet
 lda #60
 sta rats
 lda #112
 sta rats+1
 lda #$ff
 sta dir
 lda #1
 sta dir+1
 rts
tick:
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
 beq !+
 lda #5
 sta face
 lda rx
 beq !+
 dec rx
!:
 lda keys
 and #8
 beq vertical
 lda #0
 sta face
 inc rx
 lda rx
 cmp #136
 bcc vertical
 ldx room
 cpx #(CW_ROOMS-1)
 bne more
 lda feet
 cmp #176
 bne block
 lda #2
 sta state
 lda #60
 jmp beep
block:
 dec rx
 jmp vertical
more:
 cmp #148
 bcc vertical
 inc room
 jmp enter
vertical:
 lda feet
 sta old
 clc
 adc vy
 sta feet
 lda #0
 sta grounded
 lda vy
 bmi gravity
 lda feet
 cmp #176
 bcc platforms
 lda #176
 bne land
platforms:
 lda room
 asl
 clc
 adc room
 tax
 ldy #3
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
 lda got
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
 inc got
 lda #48
 jsr beep
enemies:
 lda feet
 cmp #176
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
 ldx #1
enemy:
 lda rats,x
 bpl !+
 jmp next
!:
 lda timer
 and #1
 bne collide
 lda rats,x
 clc
 adc dir,x
 sta rats,x
 cmp minX,x
 bne !+
 lda #1
 sta dir,x
!:
 lda rats,x
 cmp maxX,x
 bne collide
 lda #255
 sta dir,x
collide:
 lda feet
 cmp #164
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
 dex
 bmi !+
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
minX: .byte 25,84
maxX: .byte 72,126

render:
 // Restore full character words, including both bytes under previous actors.
 lda #>pageJob
 sta $d701
 lda #<pageJob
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
 sta $3000,y
 lda #FONT_HI
 sta $3001,y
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
 sta $3000,y
 iny
 iny
 dex
 bne !hearts-
!:
 ldx score
 lda msg4,x
 sta $3024
 ldx room
 lda msg4+1,x
 sta $3042
showFish:
 lda got
 bne draw
 ldx room
 lda fishX,x
 sta xx
 lda fishY,x
 sta yy
 jsr address
 lda fishTiles
 ldy #0
 sta ($fa),y
 iny
 lda #FONT_HI
 sta ($fa),y
 iny
 lda fishTiles+1
 sta ($fa),y
 iny
 lda #FONT_HI
 sta ($fa),y
draw:
 ldx #1
!rat:
 stx index
 lda rats,x
 bmi !skip+
 sta xx
 lda #152
 sta yy
 lda dst,x
 sta base
 lda #4
 ldy dir,x
 bpl !+
 lda #9
!:
 jsr actor
!skip:
 ldx index
 dex
 bpl !rat-
 lda hurt
 and #4
 bne done
 lda rx
 sta xx
 // A jump from the highest awning can put the top of the pose at -2.
 // Clip the source to the playfield, never index a row above the HUD.
 lda feet
 cmp #32
 bcs !+
 lda #32
!:
 sec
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
dst: .byte $74,$78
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
 lda #1                         // $7400-$7fff = FCM $01d0-$01ff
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
 lda base
 cmp #$7c
 bne scan
 lda feet
 cmp #32
 bcs scan
 // First visible source row = 32 - feet. Maximum is ten rows.
 lda #32
 sec
 sbc feet
 tax
 lda feet
 sec
 sbc #8
 sta limit
 lda #0
!skipRow:
 clc
 adc #24
 dex
 bne !skipRow-
 sta pixel+1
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
 .word 2000,0
 .byte 0
 .word $2000
 .byte 8
 .word 0
mapJob:
 .byte $0a,0,0
 .word VIEW_BYTES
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
msgLo: .byte <msg0,<msg1,<msg2,<msg3
msgHi: .byte >msg0,>msg1,>msg2,>msg3
frameLo: .fill 10,<($8000+i*576)
 .fill 10,<($a800+i*576)
 .byte <tuck,<(tuck+576)
frameHi: .fill 10,>($8000+i*576)
 .fill 10,>($a800+i*576)
 .byte >tuck,>(tuck+576)
maplo: .fill CW_ROOMS,<((WORLD & $ffff)+i*VIEW_BYTES)
maphi: .fill CW_ROOMS,>((WORLD & $ffff)+i*VIEW_BYTES)
offsets: .fill 16,floor(i/4)*80+mod(i,4)*2
rowLo: .fill 25,<($3000+i*80)
rowHi: .fill 25,>($3000+i*80)
column: .fill 32,floor(i/8)*64+mod(i,8)
palette: .import binary "../build/gen/palette.bin"

state: .byte 0
room: .byte 0
hp: .byte 0
score: .byte 0
got: .byte 0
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
rats: .byte 0,0
dir: .byte 0,0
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
.if (*>$3000) { .error "code overflow" }
// Disposable startup overlay. Never call it after resetting the game screen.
*=$3000
#import "stage2_loader.asm"
