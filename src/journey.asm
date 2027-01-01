// Stage 4e. Street assets use the v7 disk ABI. Story numbers are
// independent of the legacy LEVEL1 filename and its on-disk ID.
worldId: .byte 3
trailBank: .byte 0
goalPage: .byte >GOAL_X
cacheLast: .byte >(CAMERA_MAX/4)
restLo: .byte <CHECKPOINT_X,<TRAIL_REST
restHi: .byte >CHECKPOINT_X,>TRAIL_REST
trailLootHi: .byte $40,$51,$62,$73
homeMode: .byte 0       // 1 sleeping/title, 2 departure, 3 back home
homePose: .byte 0
selectWorld: .byte 0
homeClock: .byte 0
homeLight: .byte 0
.const HOME_ART = $80b2000
.const HOME_MAP = $813c000
.const TRAIL_BASE = $826c000
.const STREET_COPY = $828c000
.if (HOME_MAP+8*1920 > $813fc00 || CW_LEN_HOME != $ffc0 || ATLAS+895*64 > LOOT) { .error "Home atlas overflow" }
.if (CW_LEN_WOOD != $cc00 || CW_LEN_TREE != $8400+7*10*256 || CW_LEN_COURT != CW_LEN_WOOD || CW_LEN_GROVE != CW_LEN_WOOD) { .error "Trail bank layout" }
.if (levelSum+2 > GUIDE_IMAGE || savedFb >= peakLines) { .error "Campaign data overlaps resident state" }

// Skip the former first three pages of each terrain snapshot.
// Save the trusted expanded street once. All subsequent changes, including
// a direct start and a second run from the title, use exactly two transfers.
saveStreet:
 CacheRun(streetTerrain)
 CacheRun(streetActors)
 CacheRun(tablesJob)
 rts
streetTerrain: LdJob(COLLISION,STREET_COPY+$300,$600)
streetActors: LdJob(patrolData,STREET_COPY+$900,320)
trailTerrain: FromAttic(TRAIL_BASE+$300,COLLISION,$600)
trailActors: FromAttic(TRAIL_BASE+$900,patrolData,320)
// Portrait flight, city pots and trail records use this area in disjoint
// scenes. Each entry below reloads the required overlay before drawing.
.label trailPalette = $9c00
trailColors: FromAttic(TRAIL_BASE+$a40,trailPalette,260)
// Trail pickups stop at slot 107. Slots 108..151 hold the four break
// poses, a recoiling spring and the local folding bridge. Street re-entry invalidates all pickup cels.
trailTiles: FromAttic($80d9000, LOOT+108*64, 44*64)
.if (CW_LEN_DENS != $f700 || CW_LEN_EXTRAS != $fd00) { .error "Trail supplements" }
// Use both gaps between the expanded trail pickups and fruit cells.
webJob: FromAttic($80e6000, LOOT+32*64, 8*64)
webEnd: FromAttic($80e6200, LOOT+72*64, 8*64)
tablesJob: FromAttic($80cf200, $8000, $500)

nextWorld:
 lda worldId
 cmp #4
 beq !home+
 clc
 adc #1
 jsr startWorld
 lda #100
 sta chapterFrames
 rts
!home:
 jsr enterEnding
 lda #2
 sta state
 lda #60
 jmp beep

// A = destination. Lives, energy and score carry between maps. Each
// level owns its own countdown, collectibles and sleeping place.
startWorld:
 sta worldId
 tax
 lda #0
 sta lifeClock
 sta lifeClock+1
 sta swingClock
 sta swingFrame
 sta district
 lda #$ff
 sta rideId
 lda bridgeOffsets-1,x
 sta bridgeRise
 lda hp
 pha
 jsr cellarSwitch
 lda #0
 sta homeMode
 sta selectWorld
 lda worldId
 clc
 adc #5
 sta trailTerrain+11
 sta trailActors+11
 sta trailColors+11
 CacheRun(trailTerrain)
 CacheRun(trailActors)
 lda worldId
 clc
 adc #4
 sta lifeJob+11
 lda timer
 sta lifeSeed
 CacheRun(lifeJob)
 lda worldId
 cmp #3
 beq !street+
 asl
 asl
 asl
 asl
 clc
 adc #$80
 sta trailTiles+10
 CacheRun(trailTiles)
 lda worldId
 asl
 asl
 clc
 adc #$5c
 sta webJob+10
 adc #2
 sta webEnd+10
 CacheRun(webJob)
 CacheRun(webEnd)
 CacheRun(trailColors)
 ldx #11
!colour:
 .for (var c=0; c<3; c++) {
 lda trailPalette+c*12,x
 sta $d130+c*256,x
 }
 dex
 bpl !colour-
 lda trailTerrain+11
 sta trailBank
 bne !ready+
!street:
 lda #0
 sta trailBank
 CacheRun(lootJob)
!ready:
 // The same pinned loot slots now have different scenery behind them.
 ldx #ITEM_COUNT-1
 lda #$ff
!invalidate:
 sta lootPhase,x
 dex
 bpl !invalidate-
 jsr resetLevel
 jsr selectRide
 pla
 sta hp
 lda #0
 sta edge
 sta lastHud
 rts

// The title and ending share the room and use the cellar's row
// copier. Game time and enemies are frozen throughout the two visits.
enterEnding:
 lda #3
 bne !init+
enterHome:
 lda #1
!init:
 sta homeMode
 CacheRun(titleJob)
 jmp titleSetup
titleJob: FromAttic($836d000,GUIDE_IMAGE,$300)

// The guide is idle until the first world. Reload after every visit
// to the result screen, which uses this same area for progress.
.label diskMusic = $7ba0
.segmentdef Title [start=$7900]
.file [name="title.bin",segments="Title",type="bin"]
.segment Title
flightJob: FromAttic($80cf000, $9c00, 500)
homeTiles: FromAttic(HOME_ART,ATLAS,895*64)
titleSetup:
 jsr cellarSwitch
 lda #0
 sta inCellar
 sta camera
 sta camera+1
 sta worldX+1
 sta prevX+1
 sta homeClock
 sta selectWorld
 sta climbing
 sta guideShown
 sta napTicks
 lda #$ff
 sta homeLight
 sta lastHud
 CacheRun(homeTiles)
 CacheRun(flightJob)
 jmp titleInit

homeTick:
 inc timer
 ldx edge
 lda #0
 sta edge
 lda selectWorld
 beq !mode+
 jmp titleStart
!mode:
 lda homeMode
 cmp #1
 beq !title+
 txa
 and #16
 beq !idle+
 lda homeMode
 cmp #2
 beq !woods+
 jmp returnTitle
!title:
 jmp titleTick
startDeparture:
 inc homeMode
!idle:
 lda homeMode
 cmp #2
 bne homeRest
 inc homeClock
 lda homeClock
 cmp #56                       // First upright pose on the armchair
 bne !+
 jsr requestMeow
 lda homeClock
!:
 cmp #250
 bcc !show+
!woods:
 lda #1
 jmp startWorld
!show:
 lsr
 tax
 lda flightX,x
 sta worldX
 sta prevX
 lda flightY,x
 sta feet
 lda flightPose,x
 sta homePose
 lda flightLight,x
 jmp homePhase

homeRest:
 lda #68
 ldx homeMode
 cpx #3
 bne !+
 lda #58                       // room for Toffi on the cushion
!:
 sta worldX
 sta prevX
 lda #195                  // floor 576 + cushion 128 + three guard rows
 sta feet
 lda #2
 sta feet+1
 lda timer
 lsr
 lsr
 lsr
 lsr
 and #3
 ora #168
 sta homePose
 lda #0
 ldx homeMode
 cpx #3
 bne homePhase
 lda #5
homePhase:
 cmp homeLight
 beq !done+
 sta homeLight
 tax
 lda #$81
 sta cellarRows+2
 lda #3
roomMap:
 sta cellarRows+11
 lda homeLo,x
 sta cellarRows+9
 lda homeHi,x
 sta cellarRows+10
 jmp copyRoomRows
!done:
 rts
homeLo: .fill 8, <(HOME_MAP+i*1920)
homeHi: .fill 8, >(HOME_MAP+i*1920)
// Pot columns are idle throughout the prologue.
.label flightX = $9c00
.label flightY = flightX+125
.label flightPose = flightY+125
.label flightLight = flightPose+125
.if (flightLight+125 > $9e00) { .error "Invalid intro duration" }
.segment Default
