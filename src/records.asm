// Stage 8f. One RAM profile survives M, game over and new runs. The
// previous chapter's score is deliberately outside the on-disk record.
#import "../build/gen/records.inc"
.label playerProfile = PAGE+PAGE_BYTES
.label playerName    = playerProfile+8
.label ranking       = playerProfile+11  // 5 x (three glyphs, score LE)
.label bestTicks     = playerProfile+36  // 50 ticks/s including retries
.label bestScores    = playerProfile+44
.label bestPaws      = playerProfile+52
.label knownDens     = playerProfile+56
.label knownAwards   = playerProfile+57
.label clearedWorlds = playerProfile+58
.label saveSlot      = savedFb+1
.label saveStatus    = saveSlot+1
.label priorPoints   = saveStatus+1
.label pendingSlot   = priorPoints+2
.label diskMusic     = $7b00
.if (diskMusic+cw6End-cw6Left > SCRATCH) { .error "Music scratch overlaps projection" }
.if (playerProfile+64 > savedPalette || pendingSlot >= peakLines) { .error "Records overlap state" }

// Only the title and album can access the disk. Neither needs collision
// strips or guide cels. startWorld installs the terrain before playing.
.const RECORD_IO = $836b200
.const RECORD_UI = $836ba00
.const RECORD_MAP = $836c100
.if (CW_LEN_BREEZE != $d000 || CW_LEN_MOTES != $fe00 || CW_LEN_LIGHTS != $fe00 || CW_LEN_POLLEN != $c600+REC_ATLAS_BYTES-$6c00) { .error "Wrong record tails" }
#if !AUDIO_TEST_KEYS
bookJob: FromAttic(RECORD_UI,ACTOR_WORK,$700)
loadBook:
 CacheRun(bookJob)
 rts
#endif

.segmentdef Progress [start=$7900]
.file [name="progress.bin",segments="Progress",type="bin"]
.segment Progress
updateRecords:
 // Record only completed chapters, including direct starts. High scores
 // require all four, as do the three campaign awards in the album.
 ldx #55
!snapshot:
 lda playerName,x
 sta oldProfile,x
 dex
 bpl !snapshot-
 lda runAwards
 ora knownAwards
 sta knownAwards
 ldx worldId
 dex
 lda denFound
 beq !+
 lda worldBits,x
 ora knownDens
 sta knownDens
!:
 lda pawCount
 cmp bestPaws,x
 bcc !+
 sta bestPaws,x
!:
 lda worldBits,x
 and clearedWorlds
 sta playedBefore
 lda worldBits,x
 ora clearedWorlds
 sta clearedWorlds
 txa
 asl
 tax
 lda playedBefore
 beq !faster+
 lda lifeClock
 cmp bestTicks,x
 lda lifeClock+1
 sbc bestTicks+1,x
 bcs !points+
!faster:
 lda lifeClock
 sta bestTicks,x
 lda lifeClock+1
 sta bestTicks+1,x
!points:
 sec
 lda points
 sbc priorPoints
 tay
 lda points+1
 sbc priorPoints+1
 sta scoreHigh
 tya
 cmp bestScores,x
 lda scoreHigh
 sbc bestScores+1,x
 bcc !total+
 tya
 sta bestScores,x
 lda scoreHigh
 sta bestScores+1,x
!total:
 lda points
 sta priorPoints
 lda points+1
 sta priorPoints+1
 lda chaptersDone
 cmp #4
 bne !compare+
 jsr insertScore
!compare:
 lda saveStatus
 cmp #2                       // Retry after a failed save.
 beq !save+
 ldx #55
!changed:
 lda playerName,x
 cmp oldProfile,x
 bne !save+
 dex
 bpl !changed-
 rts
!save:
 CacheRun(goalIOJob)
 jmp diskSave

// Preserve earlier entries on a tie. Repeating the same score under
// identical initials never fills a second slot or wears the disk.
insertScore:
 ldx #0
!find:
 lda ranking+3,x
 cmp points
 lda ranking+4,x
 sbc points+1
 bcc !found+
 bne !next+
 lda ranking+3,x
 cmp points
 bne !next+
 .for (var i=0; i<3; i++) {
 lda ranking+i,x
 cmp playerName+i
 bne !next+
 }
 rts
!next:
 txa
 clc
 adc #5
 tax
 cpx #25
 bcc !find-
 rts
!found:
 stx firstMoved
 ldy #20
!move:
 cpy firstMoved
 beq !place+
 dey
 lda ranking,y
 sta ranking+5,y
 jmp !move-
!place:
 .for (var i=0; i<3; i++) {
 lda playerName+i
 sta ranking+i,x
 }
 lda points
 sta ranking+3,x
 lda points+1
 sta ranking+4,x
 rts
worldBits: .byte 1,2,4,8
playedBefore: .byte 0
firstMoved: .byte 0
scoreHigh: .byte 0
oldProfile: .fill 56,0
goalIOJob: FromAttic(RECORD_IO,COLLISION,$400)
.if (* > diskMusic) { .error "Progress overlaps music backup" }
.segment Default

.segmentdef Book [start=$b700]
.file [name="book.bin",segments="Book",type="bin"]
.segment Book
initRecords:
 ldx #63
 lda #0
 sta saveSlot
 sta saveStatus
!wipe:
 sta playerProfile,x
 dex
 bpl !wipe-
 lda #10                     // AMI
 sta playerName
 lda #22
 sta playerName+1
 lda #18
 sta playerName+2
 CacheRun(bookIOJob)
 jmp diskRead
bookIOJob: FromAttic(RECORD_IO,COLLISION,$400)
bookArtA: FromAttic($835c600,ATLAS,$3800)
bookArtB: FromAttic($837ca00,ATLAS+$3800,$3400)
bookArtC: FromAttic($838c600,ATLAS+$6c00,REC_ATLAS_BYTES-$6c00)
bookPage: .byte 0
bookTyping: .byte 0
bookCount: .byte 0
bookDraft: .fill 3,REC_SPACE
bookOpen:
 lda #$ff
 sta titleHelp
 sta homePose
 lda #0
 sta selectWorld
 sta edge
 lda #31
 sta last
 jsr cellarSwitch
 CacheRun(bookArtA)
 CacheRun(bookArtB)
 CacheRun(bookArtC)
 jsr bookDraw
 jmp poll_exit

bookTick:
 txa
 and #16
 beq !flip+
 jmp enterHome
!flip:
 lda bookTyping
 bne !done+
 txa
 and #12
 beq !done+
 lda bookPage
 eor #1
 sta bookPage
 jsr cellarSwitch
 jmp bookDraw
!done:
 rts

// Within a draft, even X, M and S are ordinary letters. Escape cancels.
bookKey:
 ldx bookTyping
 bne !type+
 cmp #13
 beq !begin+
 and #$df
 cmp #$53
 bne !other+
 jsr switchMusic
 jmp poll_exit
!other:
 jmp pollMenu
!begin:
 lda bookPage
 bne !done+
 inc bookTyping
 lda #0
 sta bookCount
 lda #REC_SPACE
 ldx #2
!clear:
 sta bookDraft,x
 dex
 bpl !clear-
 jmp refreshDraft
!done:
 jmp poll_exit
!type:
 cmp #27
 beq cancelDraft
 cmp #13
 beq acceptDraft
 cmp #8
 beq !del+
 cmp #$14
 beq !del+
 cmp #$a3
 beq !del+
 cmp #$7f
 bne !input+
!del:
 ldx bookCount
 beq !done-
 dex
 stx bookCount
 lda #REC_SPACE
 sta bookDraft,x
 jmp refreshDraft
!input:
 ldx bookCount
 cpx #3
 bcs !done-
 cmp #$30
 bcc !done-
 cmp #$3a
 bcs !letter+
 sbc #$2f
 jmp !add+
!letter:
 and #$df
 cmp #$41
 bcc !done-
 cmp #$5b
 bcs !done-
 sbc #$36
!add:
 sta bookDraft,x
 inc bookCount
 jmp refreshDraft
acceptDraft:
 lda bookCount
 beq !retry+
 ldx #2
!copy:
 lda bookDraft,x
 sta playerName,x
 dex
 bpl !copy-
!retry:
 lda #4
 jsr bookStatus
 CacheRun(bookIOJob)
 jsr diskSave
 // This frame included KERNAL disk latency. Skip the raster sample,
 // as at the level changes, without blanking the records page.
 lda #$1b
 sta resumeDisplay
cancelDraft:
 lda #0
 sta bookTyping
refreshDraft:
 jsr bookEditor
 jmp poll_exit

.function BookCell(n) { .return PANEL+floor(n/40)*PITCH+2*mod(n,40) }
.macro BookCursor(field) {
 lda #<BookCell(field)
 sta $fa
 lda #>BookCell(field)
 sta $fb
}
bookDraw:
 lda #5
 sta homeMode
 lda #$83
 sta cellarRows+2
 lda #6
 sta cellarRows+11
 ldx bookPage
 lda bookMapLo,x
 sta cellarRows+9
 lda bookMapHi,x
 sta cellarRows+10
 jsr copyRoomRows
 jsr render
 lda #1
 sta homeMode
 lda bookPage
 beq bookScores
 jsr bookProgress
 lda saveStatus
 jmp bookStatus

bookScores:
 lda #0
 sta bookRow
!row:
 ldx bookRow
 lda scoreOffset,x
 tax
 lda ranking+3,x
 ora ranking+4,x
 beq bookEditor
 ldy bookRow
 lda rankLo,y
 sta $fa
 lda rankHi,y
 sta $fb
 ldy #0
 .for (var i=0; i<3; i++) {
 lda ranking+i,x
 jsr bookGlyph
 }
 lda ranking+3,x
 sta bookValue
 lda ranking+4,x
 sta bookValue+1
 ldy #(2*(REC_POINTS-REC_NAME))
 jsr bookNumber
 inc bookRow
 lda bookRow
 cmp #5
 bne !row-
bookEditor:
 BookCursor(REC_EDIT)
 ldy #0
 ldx #0
!edit:
 lda bookTyping
 beq !saved+
 lda bookDraft,x
 jmp !draw+
!saved:
 lda playerName,x
!draw:
 jsr bookGlyph
 inx
 cpx #3
 bne !edit-
 lda #3
 ldx bookTyping
 bne bookStatus
 lda saveStatus
bookStatus:
 tax
 ldy statusIndex,x
 ldx #0
!copy:
 lda statusWords,y
 sta BookCell(REC_STATUS),x
 iny
 inx
 cpx #2*REC_STATUS_WIDTH
 bne !copy-
 rts
statusIndex: .fill 5,2*i*REC_STATUS_WIDTH
statusWords: .import binary "../build/gen/records-status.bin"
bookMapLo: .fill 2,<(RECORD_MAP+1920*i)
bookMapHi: .fill 2,>(RECORD_MAP+1920*i)
rankLo: .fill 5,<BookCell(REC_NAME+REC_STEP*i)
rankHi: .fill 5,>BookCell(REC_NAME+REC_STEP*i)
scoreOffset: .fill 5,i*5

bookProgress:
 lda #0
 sta bookRow
 sta bookEarned
!row:
 ldx bookRow
 lda statLo,x
 sta $fa
 lda statHi,x
 sta $fb
 lda clearedWorlds
 and bookBits,x
 beq !skip+
 inc bookEarned
 txa
 asl
 tax
 lda bestTicks,x
 sta bookValue
 lda bestTicks+1,x
 sta bookValue+1
 // MM:SS at 50 Hz. Keep sub-second precision in the stored record.
 ldy #0
 ldx #0
 jsr bookDigit
 jsr bookDigit
 lda #REC_COLON
 jsr bookGlyph
 jsr bookDigit
 jsr bookDigit
 lda bookRow
 asl
 tax
 lda bestScores,x
 sta bookValue
 lda bestScores+1,x
 sta bookValue+1
 ldy #(2*(REC_BEST-REC_TIME))
 jsr bookNumber
 ldx bookRow
 lda bestPaws,x
 cmp #6
 bcc !+
 lda #5
!:
 clc
 adc bookEarned
 sta bookEarned
 lda bestPaws,x
 ldy #(2*(REC_PAWS-REC_TIME))
 jsr bookGlyph
 lda knownDens
 and bookBits,x
 beq !no+
 inc bookEarned
 ldx #4
 bne !den+
!no:
 ldx #0
!den:
 ldy #(2*(REC_DEN-REC_TIME))
!draw:
 lda denAnswer,x
 jsr bookGlyph
 inx
 txa
 and #3
 bne !draw-
!skip:
 inc bookRow
 lda bookRow
 cmp #4
 beq !medals+
 jmp !row-
!medals:
 ldx #5
!test:
 lda knownAwards
 and bookBits,x
 beq !next+
 inc bookEarned
 lda badgeLo,x
 sta $fa
 lda badgeHi,x
 sta $fb
 txa
 clc
 adc #REC_MEDAL
 ldy #0
 jsr bookGlyph
!next:
 dex
 bpl !test-
 BookCursor(REC_PERCENT)
 ldx bookEarned
 lda bookPercents,x
 sta bookValue
 lda #0
 sta bookValue+1
 ldy #0
 ldx #6
 lda bookValue
 cmp #100
 bcs !full+
 lda #REC_SPACE
 jsr bookGlyph
 inx
 lda bookValue
 cmp #10
 bcs !tens+
 lda #REC_SPACE
 jsr bookGlyph
 inx
 jmp bookDigit
!full:
 jsr bookDigit
!tens:
 jsr bookDigit
 jmp bookDigit
bookPercents: .fill 35,floor(i*100/34)
bookBits: .byte 1,2,4,8,16,32
statLo: .fill 4,<BookCell(REC_TIME+REC_STEP*i)
statHi: .fill 4,>BookCell(REC_TIME+REC_STEP*i)
badgeLo: .fill 6,<BookCell(REC_LEFT+REC_STEP*mod(i,3)+(REC_RIGHT-REC_LEFT)*floor(i/3))
badgeHi: .fill 6,>BookCell(REC_LEFT+REC_STEP*mod(i,3)+(REC_RIGHT-REC_LEFT)*floor(i/3))
denAnswer: .byte 23,14,18,23,36,19,10,36
bookRow: .byte 0
bookEarned: .byte 0
bookValue: .word 0
bookFactorsLo: .byte <30000,<3000,<500,<50,<10000,<1000,100,10,1
bookFactorsHi: .byte >30000,>3000,>500,>50,>10000,>1000,0,0,0
bookNumber:
 ldx #4
!more:
 jsr bookDigit
 cpx #9
 bne !more-
 rts
bookDigit:
 lda #0
 sta bookNumeral
!try:
 sec
 lda bookValue
 sbc bookFactorsLo,x
 pha
 lda bookValue+1
 sbc bookFactorsHi,x
 bcc !end+
 sta bookValue+1
 pla
 sta bookValue
 inc bookNumeral
 jmp !try-
!end:
 pla
 inx
 lda bookNumeral
bookGlyph:
 sta ($fa),y
 iny
 lda #>REC_BASE
 sta ($fa),y
 iny
 rts
bookNumeral: .byte 0
bookEnd:
.if (bookEnd > got) { .error "Book overlaps pickups" }
.segment Default
