// Stage 8e. Actors stop drawing for the entire visit. Use their work
// area for the temporary code and text, leaving terrain and music live.
.label injuryCount   = rested+1
.label denFound      = rested+2
.label chaptersDone  = rested+3
.label runItems      = rested+4
.label runDens       = rested+5
.label runAwards     = rested+6
.label chapterAwards = rested+7
.label goldCount     = rested+8
.label pawCount      = rested+9
.label chapterItems  = rested+10
.if (chapterItems >= rats) { .error "Results overlap patrols" }
.const PANEL = SCREEN+PITCH+2*STREET_SLOT
.const ALBUM = $8390000
.const ALBUM_MAP = ALBUM+$700
.const ALBUM_TILES = ALBUM_MAP+4*1920
.const ALBUM_SIZE = CW_LEN_ALBUM-(ALBUM_TILES-ALBUM)
.if (ALBUM_SIZE <= 0 || ATLAS+ALBUM_SIZE > LOOT || (ALBUM_SIZE & 63) != 0) { .error "Album atlas overflow" }
albumJob: FromAttic(ALBUM,ACTOR_WORK,$700)
openAlbum:
 CacheRun(albumJob)
 jmp albumScore

.segmentdef Results [start=$b700]
.file [name="results.bin",segments="Results",type="bin"]
.segment Results
albumScore:
 // Read the actual chapter flags once, before startWorld resets them.
 lda #$ff
 sta chapterFrames
 lda #0
 sta edge
 sta phase
 sta chapterAwards
 lda goldTaken
 clc
 adc goldTaken+1
 adc goldTaken+2
 sta goldCount
 adc score
 adc coils
 adc treats
 sta chapterItems
 adc runItems
 sta runItems
 lda denFound
 adc runDens
 sta runDens
 inc chaptersDone
 ldx worldId
 dex
 // One paw for reaching the goal, then half, all, den and no injury.
 lda #1
 sta pawCount
 lda chapterItems
 asl
 cmp albumTargets,x
 bcc !den+
 inc pawCount
 lda chapterItems
 cmp albumTargets,x
 bne !den+
 inc pawCount
!den:
 lda denFound
 beq !safe+
 inc pawCount
!safe:
 lda injuryCount
 bne !fish+
 inc pawCount
 inc chapterAwards
!fish:
 lda score
 cmp albumFish,x
 bne !fast+
 lda goldCount
 cmp #ALBUM_GOLD
 bne !fast+
 lda chapterAwards
 ora #2
 sta chapterAwards
!fast:
 lda gameMode
 cmp #1
 beq !run+                // Untimed tours do not earn Wirbelwind.
 // lifeClock includes earlier attempts even if a timeout reset the HUD.
 lda lifeClock
 cmp #<(90*50+1)
 lda lifeClock+1
 sbc #>(90*50+1)
 bcs !run+
 lda chapterAwards
 ora #4
 sta chapterAwards
!run:
 lda chapterAwards
 ora runAwards
 ldx chaptersDone
 cpx #4
 bne !store+
 ldx runDens
 cpx #4
 bne !lives+
 ora #8
!lives:
 ldx lives
 cpx #START_LIVES
 bne !perfect+
 ora #16
!perfect:
 ldx runItems
 cpx #ALBUM_TOTAL
 bne !store+
 ora #32
!store:
 sta runAwards
 and #$38
 ora chapterAwards
 sta visibleAwards
#if !AUDIO_TEST_KEYS
 CacheRun(progressJob)
 jmp updateRecords
#else
 rts
#endif
progressJob: FromAttic($836b700,GUIDE_IMAGE,$300)

// The map and tiles use the same path as the title and cellar. Only
// one page copy per chapter. Neither cache nor sprites are live here.
albumTiles: FromAttic(ALBUM_TILES,ATLAS,ALBUM_SIZE)
albumMapLo: .fill 4,<(ALBUM_MAP+i*1920)
albumMapHi: .fill 4,>(ALBUM_MAP+i*1920)
albumAge: .byte 0
albumTips: .byte 0
visibleAwards: .byte 0
albumPresent:
 lda albumAge
 beq !new+
 jmp albumAnimate
!new:
 jsr cellarSwitch
 lda #0
 sta camera
 sta camera+1
 lda #$ff
 sta homePose
 sta cached
 sta cached+1
 sta cachedY
 lda #4
 sta homeMode
 CacheRun(albumTiles)
 lda #$83
 sta cellarRows+2
 lda #9
 sta cellarRows+11
 ldx worldId
 lda albumMapLo-1,x
 sta cellarRows+9
 lda albumMapHi-1,x
 sta cellarRows+10
 jsr copyRoomRows
 jsr render
 lda #0
 sta homeMode
 jsr albumValues
 lda gameMode
 beq !classic+
 CacheRun(timesJob)
 jsr drawTimes
!classic:
 jsr albumLabels
#if !AUDIO_TEST_KEYS
 lda saveStatus
 cmp #2
 bne !ok+
 ldx #27
!warning:
 lda albumWarning,x
 sta PANEL+26,x
 lda albumWarning+28,x
 sta PANEL+26+PITCH,x
 dex
 bpl !warning-
!ok:
#endif
 ldx #5
!award:
 lda visibleAwards
 and prizeBits,x
 beq !next+
 lda prizeLo,x
 sta $fa
 lda prizeHi,x
 sta $fb
 txa
 asl
 asl
 clc
 adc #18
 jsr stampBadge
!next:
 dex
 bpl !award-
 inc albumAge
 rts

.const STATS = PANEL+7*PITCH+26
.const RIBBONS = PANEL+6*PITCH+42
.const RATING = PANEL+21*PITCH+4
prizeBits: .byte 1,2,4,8,16,32
prizeLo: .fill 6,<(RIBBONS+(2*i+2*floor(i/3))*PITCH)
prizeHi: .fill 6,>(RIBBONS+(2*i+2*floor(i/3))*PITCH)
albumAnimate:
 lda albumAge
 cmp #60
 bcs !done+
 inc albumAge
 ldx pawCount
 dex
!test:
 cmp pawTime,x
 beq !stamp+
 dex
 bpl !test-
!done:
 rts
!stamp:
 lda pawLo,x
 sta $fa
 lda #>RATING
 sta $fb
 lda #42
 jsr stampBadge
 inc $fb
 ldy #(2*PITCH-256)
 bne stampRow
pawTime: .byte 5,15,25,35,45
pawLo: .fill 5,<(RATING+6*i)
.if ((RATING >> 8) != ((RATING+24) >> 8)) { .error "Rating crosses a page" }
stampBadge:
 ldy #0
 jsr stampRow
 ldy #PITCH
stampRow:
 jsr stampGlyph
stampGlyph:
 sta ($fa),y
 iny
 pha
 lda #$10
 sta ($fa),y
 pla
 iny
 clc
 adc #1
 rts

// One or two digits in the existing aligned slots. Suppressing a leading
// zero leaves the last pixel of a long label intact.
.macro AlbumNumber(value,address) {
 lda value
 jsr albumPair
 sta address+2
 lda #$10
 sta address+3
 cpx #0
 beq !single+
 stx address
 sta address+1
!single:
}
albumPair:
 ldx #0
!ten:
 cmp #10
 bcc !done+
 sbc #10
 inx
 bne !ten-
!done:
 rts
.const COLLECTED = PANEL+13*PITCH+58
albumValues:
 // The running item count uses the same denominators as the awards.
 lda runItems
 cmp #100
 bcc !pair+
 sbc #100
 pha
 lda #1
 sta COLLECTED
 lda #$10
 sta COLLECTED+1
 pla
 jsr albumPair
 jmp !digits+
!pair:
 jsr albumPair
 cpx #0
 beq !one+
!digits:
 stx COLLECTED+2
 ldx #$10
 stx COLLECTED+3
!one:
 sta COLLECTED+4
 lda #$10
 sta COLLECTED+5
 AlbumNumber(score,STATS)
 AlbumNumber(coils,STATS+2*PITCH)
 AlbumNumber(treats,STATS+4*PITCH)
 AlbumNumber(goldCount,STATS+6*PITCH)
 AlbumNumber(injuryCount,STATS+10*PITCH+6)
 lda denFound
 beq !no+
 lda #11
 ldy #4
 bne !den+
!no:
 lda #14
 ldy #0
!den:
 sta STATS+8*PITCH+2,y
 pha
 lda #$10
 sta STATS+8*PITCH+3,y
 pla
 clc
 adc #1
 iny
 iny
 cpy #8
 bcc !den-
 // Convert the unsigned HUD seconds without changing its saved digits.
 ldx #0
 ldy timeLeft+1
 lda timeLeft
!minute:
 cpy #0
 bne !sub+
 cmp #60
 bcc !emit+
!sub:
 sec
 sbc #60
 bcs !+
 dey
!:
 inx
 bne !minute-
!emit:
 stx STATS+12*PITCH+2
 jsr albumPair
 stx STATS+12*PITCH+6
 sta STATS+12*PITCH+8
 lda #$10
 sta STATS+12*PITCH+3
 sta STATS+12*PITCH+7
 sta STATS+12*PITCH+9
 rts

// Left or right reveals the criteria without losing the badges or rating.
albumToggle:
 lda albumTips
 eor #1
 sta albumTips
albumLabels:
 ldx albumTips
 lda textLo,x
 sta albumRead+1
 lda textHi,x
 sta albumRead+2
 ldx #0
!prize:
 clc
 lda prizeLo,x
 adc #6
 sta $fa
 lda prizeHi,x
 adc #0
 sta $fb
 ldy #0
!copy:
albumRead:
 lda albumText
 sta ($fa),y
 inc albumRead+1
 bne !+
 inc albumRead+2
!:
 iny
 cpy #28
 bne !+
 ldy #PITCH
!:
 cpy #(PITCH+28)
 bne !copy-
 inx
 cpx #6
 bne !prize-
 rts
textLo: .byte <albumText,<(albumText+336)
textHi: .byte >albumText,>(albumText+336)
#import "../build/gen/album.inc"
timesJob: FromAttic($836db00,COLLISION,$400)
albumEnd:
.if (albumScore != ACTOR_WORK || albumEnd > got) { .error "Results overlay too large" }
.segment Default
