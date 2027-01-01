.cpu _45gs02
// Ami - Heimweg. Native MEGA65 PAL
#import "../build/gen/stage2.inc"
.const ATLAS = $40000
.const CACHE_COLS = 41
.const FONT = $58000
// The 41-column cache ends at $547ff. The next 72 cells hold
// transient ambience composites, then come the pickup cells.
.const LOOT_SOURCE = $8340000
.const LOOT = $55a00
.const LOOT_BYTES = 152*64       // 144 pickup cells and eight fire-escape glyphs
.const ICONS = $5fd00
.const ICON_BYTES = 12*64   // Two sky cells, then five icon/guard pairs.
.const START_LIVES = 3
.const ENERGY = 9
.const RETRY = 4
.const PICKUPS = 48             // 46 items and two reserved flags
// Stage 5h. The projection is DMA-only. Keep its 32 doubled rows in
// Attic RAM and give the VIC the four finished composites in bank 5.
.const WORLD = $8259000
.const PROJ_BYTES = CACHE_COLS*4
.const ACTOR_TILES = $59000
.const ACTOR_WORK = $b700
.const FOE_BASE = $bc00
.const WALL_BASE = $59c00
.const COLLISION = $7300
.const GUIDE_IMAGE = COLLISION+$600
.const WALL_SOURCE = $8310000
.const BOOT_BASE = $3000
.const BOOT_SIZE = $a00
.const WZ_BASE = $8000
.const LOADER_SPARE = $8300800
.const SCRATCH = $7c00
.const ACTOR_BASE = $7d00
// Stage 4d10. Screen and expanded patrols share the space between
// the actor frames and the pot buffers after decompression finishes.
.const SCREEN = $8500
.const PAGE = $9f00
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
.const POT_SLOT = 86
// End with a transparent cell at 319. It reaches the right edge even
// at fine X = 7 and avoids starting the last fetch inside the border.
.const AMI_SKIP = $113f
.const FOE_SOURCE = $8330000
.const VISIBLE = SCREEN
.const BIAS = 7
.const PAL_TOP = 88
.const HUD = PAGE+2
.const ROW_BYTES = CW_COLS*2
.const HUD_WRAP = VISIBLE+PITCH
.const PAGE_BYTES = BUFFER_ROWS*PITCH
// CWLV v7 uses 512 columns in all four worlds. Preserve the patrol slots
// and shared RAM record offsets used by the trail and street engines.
.const CITY_WIDTH = 4096
.const TRAIL_WIDTH = CITY_WIDTH
.const TRAIL_START_ROW = 48
.const TRAIL_ROOMS = TRAIL_WIDTH/512
.const TRAIL_PATROLS = 2*TRAIL_ROOMS
.const TRAIL_REST = TRAIL_WIDTH/2-12
.const CAMERA_MAX = CITY_WIDTH-320
.if ((CW_ROWS-TRAIL_START_ROW)*TRAIL_WIDTH/4 != $c000 || (TRAIL_WIDTH/4 & $ff) != 0 || (CITY_WIDTH & 1023) != 0) { .error "Invalid playable size" }
.const FONT_HI = FONT >> 14
.if (CW_ROOMS != 16 || CW_COLS != 512 || CW_ROWS != 96 || CW_LEN_MAP != 48*ROW_BYTES || CW_LEN_LOW != CW_LEN_MAP) { .error "Invalid street geometry" }
.if (SCRATCH+256 > ACTOR_BASE || PROJ_BYTES > 256 || (SCRATCH & 255) != 0) { .error "Buffers overlap" }
.if (PITCH != 192 || PAGE-SCREEN != $1a00 || GUARD != 3 || BUFFER_ROWS < 29) { .error "Check actor stride and guards" }
.if (ACTOR_WORK+20*64 > FOE_BASE || (ACTOR_WORK & 255) != 0) { .error "Actor workspace overflow or misalignment" }
.if ((ACTOR_TILES & 255) != 0 || ACTOR_TILES+4*768 > WALL_BASE) { .error "Actor glyphs overlap or are misaligned" }
.if ((ACTOR_TILES >> 14) != ((ACTOR_TILES+4*768-1) >> 14)) { .error "Actor slots must share a glyph page" }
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
 lda #0                      // RUN after X or a failed load always starts fresh
 sta state
 jsr unpackLoader
 jsr load_stage2
 // Restore the displaced game code even on a failed Attic probe.
 // LdRun saves the carry flag returned by the loader.
 LdRun(restoreCodeJob)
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
setupDisplay:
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
 jsr audioInit
 jsr initAmi
 jsr initCache
 jsr initDepth
 jsr saveStreet
 lda #0
 sta gameMode
#if !AUDIO_TEST_KEYS
 jsr loadBook
 jsr initRecords
#endif
 jsr beginRound
 lda #0
 sta keys
 sta menuRequest
 sta edge
 sta timer
 sta sound
 sta cardShown
 sta resumeDisplay
 sta peakLines
 sta peakLines+1
 sta maskData+1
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
 lda menuRequest
 beq !+
 jsr returnTitle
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
 jsr audioTick
 jsr palFrame
 jsr presentFrame
 lda resumeDisplay
 bne !resume+
 jsr sampleRaster
 jmp loop
!resume:
 sta $d011
 lda #0
 sta resumeDisplay
 jmp loop
returnTitle:
 lda #0
 sta $d011
 lda #$1b
 sta resumeDisplay
 lda #0
 sta state
 sta menuRequest
 sta edge
beginRound:
 jsr reset
 jsr enterHome
 lda #31                 // Ignore held directions and fire on title entry.
 sta last
 lda #0
 sta state
 rts
menuRequest: .byte 0
// Lives and points belong to the run. The clock, items and basket
// belong to a level. A retry enters spawn below and keeps both sets.
reset:
 lda #START_LIVES
 sta lives
 lda #0
 sta points
 sta points+1
 sta priorPoints
 sta priorPoints+1
 sta raceElapsed
 sta raceElapsed+1
 sta raceElapsed+2
 sta chaptersDone
 sta runItems
 sta runDens
 sta runAwards
resetLevel:
 jsr startClock
 lda #0
 sta chapterFrames
 sta room
 sta score
 sta treats
 sta coils
 // The basket, actual hits and den visit belong to the chapter, across retries.
 ldx #(denFound-got)
!clearLoot:
 sta got,x
 dex
 bpl !clearLoot-
 jsr resetStreet
 jsr resetBonuses
spawn:
 jsr resetProps
 jsr resetFalls
 lda #ENERGY
 sta hp
 lda #0
 sta hurt
 sta napTicks
 sta washTicks
 ldx #7
!guides:
 sta guideTime,x
 dex
 bpl !guides-
 ldx #15
!birds:
 sta birdTime,x
 dex
 bpl !birds-
 sta face
 sta vy
 sta landing
 sta attack
 sta worldX
 sta worldX+1
 sta prevX
 sta prevX+1
 sta pan
 sta climbing
 sta vineLock
 sta dropRequest
 sta looking
 sta lookDelay
 sta ducked
 sta jumping
 jsr clearWall
 sta strideTick
 sta wallAge
 sta phase
 sta camera
 sta camera+1
 lda #>CAMERA_BOTTOM
 sta cameraY+1
 lda #<CAMERA_BOTTOM
 sta cameraY
 lda #$ff
 sta cached
 sta cached+1
 sta cachedY
 sta lastHud
 ldx #(2*CW_ROOMS-1)
!initPair:
 lda #0
 sta riseTick,x
 sta foePhase,x
 sta foeFrame,x
 lda homeY,x
 sta ratY,x
 // Crows can cross a vertical page boundary before a retry.
 ldy patrolIDs,x
 lda profileYHi,y
 sta ratYHi,x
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
 lda homeMode
 beq !+
 jmp homeTick
!:
 lda state
 // Retry and game over only respond to a fresh press. Freeze the last
 // view even when Down was held at the end of a flight or a climb.
 cmp #3
 bcc !active+
 lda edge
 and #16
 bne !active+
 sta edge
 rts
!active:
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
 bit chapterFrames
 bmi !summary+
 jsr stepWash
 lda homeMode
 beq !+
!summary:
 rts
!:
 lda #0
 sta edge
 ldx state
 cpx #3
 bcc !track+
 // Complete the landing before freezing, even on a long fall into water.
 sta phase
 jmp follow
!track:
 jsr updateStride
 lda inCellar
 beq !street+
 rts
!street:
 jsr updateNap
 jmp follow
update:
 inc timer
 lda state
 cmp #1
 beq play
 lda edge
 and #16
 beq !waitForFire+
 // A restart from far away can replace all visible columns at once.
 // Hide the old playfield until the new page and actors are complete.
 lda state
 bne !restart+
 // The title already shows the starting viewport. Reuse its cache.
 inc state
 rts
!restart:
 cmp #RETRY
 bne returnFromEnding
 lda #0
 sta $d011
 lda #$1b
 sta resumeDisplay
 lda timeLeft
 ora timeLeft+1
 bne !resume+
 jsr startClock             // A timeout grants a fresh 6:30.
!resume:
 jsr spawn
 lda #0
 sta room
 lda rested
 beq !protect+
 ldx #0
 lda trailBank
 beq !+
 inx
!:
 lda restLo,x
 sta worldX
 sta prevX
 sec
 sbc #128
 sta camera
 lda restHi,x
 sta worldX+1
 sta prevX+1
 sbc #0
 sta camera+1
 lda worldX+1
 lsr
 sta room
!protect:
 lda #64
 sta hurt
!waitForFire:
 rts
returnFromEnding:
 jmp returnTitle
play:
 lda trailBank
 ora inCellar
 bne !+
 jsr startleBirds
!:
 jsr stepClock
 bcc !move+
 // Resolve the timeout before collisions so it only costs one life.
 lda #0
 sta hp
 sta napTicks
 sta hurt                   // Never freeze Ami in the invisible part of a blink.
 lda #3
 jsr beep
 jmp loseLife
!move:
 jsr cellarDoor
 bcc !+
 rts
!:
 jsr readDrop
 lda inCellar
 bne !step+
 jsr stepProps
 jsr stepSwing
 lda trailBank
 bne !step+
 jsr stepFriend
!step:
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
 jsr dropStep
 bcc !+
 jmp vertical
!:
 lda edge
 and #16
 beq !+
 lda #11
 sta attack
 lda #10
 jsr beep
!:
 jsr groundInput
 bcc !+
 jmp collect
!:
 jsr tryJump
 lda inCellar
 bne !+
 jsr surfaceJump
!:
 lda grip
 beq !normal+
 dec grip
 lda keys
 and #2
 bne !release+
 lda keys
 and #$f3
 eor #12
 eor wallDir
 sta keys
 jmp !normal+
!release:
 lda #0
 sta grip
!normal:
 lda wallTime
 beq !+
 dec wallTime
!:
 lda kickTicks
 beq !+
 dec kickTicks
 // sampleInput already captured the physical stick in last.
 lda keys
 and #$f3
 ora lastWall
 sta keys
!:
#import "world.asm"
#import "street_actions.asm"
#import "street_play.asm"
#import "mousehole.asm"
#import "cellar.asm"
#import "wall_jump.asm"
#import "climb.asm"
#import "sneak.asm"
#import "nap.asm"

#import "scroll.asm"
#import "parallax.asm"

render:
 jsr preparePage
 jsr depthPage
 // Keep the text and its guarded second span until a status byte changes.
 ldx #10
!check:
 lda state,x
 cmp lastHud,x
 bne !refresh+
 dex
 bpl !check-
 jmp !copy+
!refresh:
 ldx #10
!save:
 lda state,x
 sta lastHud,x
 dex
 bpl !save-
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
 bne !round+
 // The room supplies the title. Keep the shared ACTORS library and
 // its level signature intact, blank only the displayed glyphs.
 ldx #78
 lda #1
!clearTitle:
 sta HUD,x
 dex
 dex
 bpl !clearTitle-
 jmp !wrapStart+
!round:
 cmp #1
 beq !playing+
 cmp #RETRY
 beq !retry+
 ldy #26                     // Win or loss
 jsr drawPoints
 jmp !wrapStart+
!playing:
 inc HUD+33                  // v and l in Lvl. use the icon bank
 inc HUD+35
 ldx worldId
 lda msg4,x
 sta HUD+38
 ldx hp
 beq !score+
 lda #HEART
 ldy #10
!hearts:
 sta HUD,y
 iny
 iny
 dex
 bne !hearts-
!score:
 ldy #46
 bne !lives+
!retry:
 ldy #50
!lives:
 inc HUD+3                   // Cat and multiplication sign
 inc HUD+5
 ldx lives
 lda msg4,x
 sta HUD+6
 lda rested
 beq !plain+
 lda #62                     // Only a saved midpoint lights the crescent
 sta HUD+62
!plain:
 jsr drawStatus
!wrapStart:
 // Stage 2i2. Even text cells wrap to their following sky guard.
 // A space uses $1601 on both rows. Its preceding cell is solid sky
 // at $1600, clear of the cell at $15ff.
 ldx #78
!wrap:
 lda HUD,x
 ora #1
 sta PAGE+PITCH+2,x
 lda HUD+1,x
 sta PAGE+PITCH+3,x
 dex
 dex
 bpl !wrap-
!copy:
 // Restore all guard rows as well as both bytes under previous actors.
 CacheRun(pageJob)
 lda #BIAS
 sta VISIBLE
 sta HUD_WRAP
 ldx fineY
 lda hudShift,x
 sta VISIBLE+1
 sta HUD_WRAP+1
 lda streetMask,x
 cmp maskData+1
 beq !unchanged+
 sta maskData+1
 CacheRun(maskJob)
!unchanged:
 lda #0
 sta guideShown
 lda inCellar
 beq !street+
 jsr drawGold
 jsr streetTokens
 jmp drawAmi
!street:
 lda homeMode
 beq !+
 jsr streetTokens
 lda homePose
 cmp #255
 beq !gone+
 jmp drawAmi
!gone:
 rts
!:
 jsr drawScene
 lda trailBank
 beq !city+
 jsr drawSwing
 jsr drawFruit
 jsr drawTrail
 jmp !trail+
!city:
 jsr drawSwing
 jsr drawGuide
!trail:
 jsr drawStreetActions
 jsr drawWeb
 lda #0
 sta drawnFoes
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
 lda trailBank
 bne !trail+
 jsr drawDangerRRB
 jmp drawAmi
!trail:
 jsr drawTrailWarning
 jmp drawAmi

#import "status.asm"
lastHud: .fill 11,0
#import "ami_motion.asm"
// One 12-glyph slot per visible actor. Its page also gives the low
// glyph byte after two shifts. The high glyph byte is shared.
dst: .fill 4, >(ACTOR_TILES+i*768)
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
// Composite the lower three tile rows over the street behind each enemy.
actor:
 lda #<FOE_BASE
 sta pixel+1
 lda #>FOE_BASE
 sta pixel+2
 lda yy
 cmp #(256-CW_RAT_ROWS+1)
 bcc !normal+
 // Clamp the destination to the first field row. Skip one 24-byte
 // source line per hidden pixel row. The VIC masks the fine scroll.
 clc
 adc #(CW_RAT_TOP+CW_RAT_ROWS)
 sta limit
 lda #CW_RAT_TOP
 sta line
 lda #<FOE_BASE
!advance:
 clc
 adc #24
 bcc !+
 inc pixel+2
!:
 inc yy
 bne !advance-
 sta pixel+1
 jmp !start+
!normal:
 and #7
 clc
 adc #CW_RAT_TOP
 sta line
 adc #CW_RAT_ROWS
 sta limit
!start:
 jsr address
 lda actorDest+1
 asl
 asl
 sta number
 lda #>ACTOR_WORK
 sta tileDst+1
 lda #0
 sta tileDst
 lda #4
 sta cell
copy:
 // Physical byte address = FCM word << 6. A previous actor in bank 5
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
 lda #>(ACTOR_TILES>>6)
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
scan:
 ldx line
 txa
 lsr
 lsr
 lsr
 clc
 adc #>(ACTOR_WORK-256)     // Skip the transparent top row.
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
 lda FOE_BASE,y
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
 // Finish this slot before another actor samples the same background.
 CacheRun(actorJob)
 rts
actorJob:
 .byte $0a,0,0
 .word 12*64,ACTOR_WORK
 .byte 0
actorDest: .word ACTOR_TILES & $ffff
 .byte ACTOR_TILES >> 16
 .word 0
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
mapJob: FromAttic(WORLD,PAGE,82)
.label mapCount = mapJob+7
.label mapSrc = mapJob+9
.label mapDst = mapJob+12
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
// CWLV v7 binds maps and patrol IDs to the shared library.
.const LEVEL_SLOTS = 5
.const LEVEL_ENTRY = 7
.const LEVEL_SIZE = 16 + LEVEL_SLOTS*LEVEL_ENTRY + 4 + 342 + 32 + 2
// The header must survive the WZ ring and all retries.
// The shorter directory ends at the original records. The three
// trail worlds use all 76 preceding bytes for falling objects.
.label levelHeader = COLLISION+CW_LEN_COL+21
.label levelDirectory = levelHeader+16
.label levelLibrary = levelDirectory+LEVEL_SLOTS*LEVEL_ENTRY
.label levelRecords = levelLibrary+4
.if (levelRecords != COLLISION+$44c) { .error "Mismatched trail records" }
.label patrolIDs = levelRecords+342
.label levelSum = patrolIDs+32
.if (COLLISION+CW_LEN_COL > levelHeader || levelSum+2 > GUIDE_IMAGE) { .error "Header buffer overlap" }
.label patrolData = SCREEN+PAGE_BYTES
.if (patrolData+320 > $9c00) { .error "Patrols overlap pot buffers" }
.label afterProfiles = *
*=$20a4 "Trusted profiles"
#import "../build/gen/library.asm"
.if (* > $2100) { .error "Profiles overlap SYS" }
*=afterProfiles "Game data and loader"
#import "../build/gen/hud.asm"
.if (vineXHi != vineX+CW_ROOMS || vineTop != vineX+2*CW_ROOMS || vineTopHi != vineX+3*CW_ROOMS || vineBottom != vineX+4*CW_ROOMS || vineBottomHi != vineX+5*CW_ROOMS) { .error "Climbing lane layout" }
#import "tile_cache.asm"
#import "loot_motion.asm"
#import "ambience.asm"
#import "enemies.asm"
#import "guide.asm"
#import "ami_rrb.asm"
#import "exit.asm"
msgLo: .byte <msg0,<msg1,<msg2,<msg3,<retryMsg
msgHi: .byte >msg0,>msg1,>msg2,>msg3,>retryMsg
offsets: .fill 16,<(floor(i/4)*PITCH+mod(i,4)*2)
rowLo: .fill BUFFER_ROWS,<(SCREEN+i*PITCH)
rowHi: .fill BUFFER_ROWS,>(SCREEN+i*PITCH)
.if (column != ACTOR_BASE+210 || column+32 > amiColumns) { .error "Invalid actor column lookup" }
.label palette = amiColumns+4*84
.if (palette+3*48+32 != $8000) { .error "Unexpected palette size" }

resumeDisplay: .byte 0
state: .byte 0
room: .byte 0
hp: .byte 0
score: .byte 0      // Fish collected, as in Stage 3d1.
treats: .byte 0
coils: .byte 0
lives: .byte 0
points: .word 0
timeLeft: .word 0
subSecond: .byte 0
.if (timeLeft != state+9 || lives != state+6 || score != state+3) { .error "HUD state must be contiguous" }
// Writable arrays share the retired pickup buffer. reset and spawn
// populate them before the first rendered frame, including a warm RUN.
.label got = $be00
.label rested = got + PICKUPS
.label rats = $be40           // Keep the existing arrays after the single save byte.
.label ratHi = rats + 2*CW_ROOMS
.label dir = ratHi + 2*CW_ROOMS
.label foePhase = dir + 2*CW_ROOMS
.label foeFrame = foePhase + 2*CW_ROOMS
.label riseTick = foeFrame + 2*CW_ROOMS
.label riseDx = riseTick + 2*CW_ROOMS
.label riseSlope = riseDx + 2*CW_ROOMS
.if (got < FOE_BASE+384 || rested >= rats || riseSlope+2*CW_ROOMS > $c000) { .error "Street state overlaps actor buffer" }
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
xx: .byte 0
yy: .byte 0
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

// Stage 2j. Elapsed logical PAL lines since the sync at line 249.
// A 9-bit sample, modulo one frame. Exclude cold starts and blanked
// restarts. The high-water mark survives X, and is reset on RUN.
.label peakLines = $b600
.if (peakLines <= savedFb || peakLines+2 > ACTOR_WORK) { .error "Timing slot overlaps the BASIC snapshot" }
// After loading, reuse this page of WZ history for arrays that the
// game always initializes. Keep the two pairs cleared by a single loop
// contiguous (guideTime/alleyTime and cartonFrame/cartonTime).
.label lootPhase = peakLines+2           // initLootFrames, then startWorld
.label escapeStep = lootPhase+ITEM_COUNT // resetStreet
.label spent = escapeStep+4
.label covered = spent+N_DANGER
.label birdTime = covered+N_POTS         // spawn
.label guideTime = birdTime+16
.label alleyTime = guideTime+4
.label cartonFrame = alleyTime+4         // resetProps
.label cartonTime = cartonFrame+4
.label lidTicks = cartonTime+4
.label lineWon = lidTicks+8              // resetBonuses
.label goldTaken = lineWon+4
.label fruitWorkspace = $b690
.if (goldTaken+3 > fruitWorkspace || fruitWorkspace >= ACTOR_WORK) { .error "Level state overlaps fruit or actor buffer" }
sampleRaster:
 lda $d012
 ldx $d011
 cmp $d012
 bne sampleRaster
 cpx #$80
 bcs !tail+
 cmp #249
 bcs !tail+
 adc #(312-249)               // Wrapped into the next PAL field.
 ldx #0
 bcc !compare+
 inx
 bne !compare+
!tail:
 adc #6                       // Carry set, lines 249..311 need (lo+7) mod 256.
 ldx #0
!compare:
 cpx peakLines+1
 bcc !done+
 bne !save+
 cmp peakLines
 bcc !done+
!save:
 sta peakLines
 stx peakLines+1
!done:
 rts

// The disk code temporarily replaces part of the game at boot.
#import "journey.asm"
#import "web.asm"
#import "fruit.asm"
#import "swing.asm"
requestedLevel: .byte 1
currentLevel:   .byte 1
#import "audio.asm"
// Append new resident modules here to keep the SID tables on their pages.
#import "swing_draw.asm"
#import "title.asm"
#import "postcards.asm"
#import "sid_mix.asm"
#import "cw6.asm"
#import "toffi_hello.asm"
#import "wash.asm"
#import "results.asm"
#import "records.asm"
#import "times.asm"
#import "record_io.asm"
#import "stage2_loader.asm"
