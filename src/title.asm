// Stage 6a. Sleeping room, five destinations and a two-page field guide.
// The fixed ride banks have a 15 KiB gap before the centres at $fc00.
// Both tile transfers end within one bank. The title occupies only
// cache slots that are invalidated on entry to a world.
.const TITLE_MAP = $816c000
.const TITLE_A = ATLAS+895*64
.const TITLE_B = $50000
.if ((TITLE_MAP & $ffff) != (HOME_MAP & $ffff)) { .error "Title and room row offsets differ" }
.if (TITLE_A+129*64 != TITLE_B || TITLE_B+240*64 > ATLAS+CACHE_COLS*32*64) { .error "Title cells overflow" }
.if ((TITLE_MAP & $ffff)+7*1920+160 > $fc00 || CW_LEN_CRADLE != $fc80 || CW_LEN_RAIL != $fc80 || CW_LEN_FERRY != $fc80) { .error "Title data overlaps ride paths" }
.segment Title
titleArtA: FromAttic($815c000,TITLE_A,129*64)
titleArtB: FromAttic($817c000,TITLE_B,240*64)
.segment Default
gameMode: .byte 0          // 0 classic, 1 exploration, 2 race
titleChoice: .byte 0      // 0 whole story, 1..4 start in a world
titleHelp:   .byte 0      // 0 closed, 5 controls, 6 tips

.segment Title
titleInit:
 lda #0
 sta titleChoice
 sta titleHelp
 lda homeMode
 cmp #1
 beq !show+
 jmp homeRest
!show:
 CacheRun(titleArtA)
 CacheRun(titleArtB)
 jmp titleRefresh

// H always opens the controls. Repeated keys cannot close the page.
.segment Default
titleKey:
 cmp #$54                    // T is also available on one-button sticks.
 bne !+
 ldx homeMode
 cpx #1
 bne !done+
 ldx titleHelp
 bne !done+
 jsr titleCycle
 jmp poll_exit
!:
#if !AUDIO_TEST_KEYS
 cmp #$52                    // R opens the records from the armchair.
 bne !+
 ldx homeMode
 cpx #1
 bne !done+
 jsr loadBook
 jmp bookOpen
!:
#endif
 cmp #$48
 bne !other+
 ldx homeMode
 cpx #1
 bne !done+
 lda titleHelp
 bne !done+
 jsr titleOpen
!done:
 jmp poll_exit
!other:
 jmp pollMenu

// X contains only new edges. Leave a held direction alone until release,
// including when a player returns to the title with the stick deflected.
.segment Title
titleCycle:
 ldx gameMode
 inx
 cpx #3
 bcc !+
 ldx #0
!:
 stx gameMode
 jmp titleRefresh

titleTick:
#if !AUDIO_TEST_KEYS
 bit titleHelp
 bpl !+
 jmp bookTick
!:
#endif
 txa
 and #16
 bne !fire+
 txa
 and #15
 cmp #4
 beq !left+
 cmp #8
 beq !right+
 cmp #1
 beq !toggle+
 cmp #2
 bne !rest+
 lda titleHelp
 beq titleCycle
 bne !close+
!rest:
 jmp homeRest
!toggle:
 lda titleHelp
 bne !close+
titleOpen:
 lda #5
 bne !help+
!left:
 lda titleHelp
 bne !flip+
 ldx titleChoice
 bne !dec+
 ldx #5
!dec:
 dex
 jmp !store+
!right:
 lda titleHelp
 bne !flip+
 ldx titleChoice
 inx
 cpx #5
 bcc !store+
 ldx #0
!store:
 stx titleChoice
 jmp titleRefresh
!flip:
 eor #3                   // 5 <-> 6, preserving the selected destination
 bne !help+
!fire:
 lda titleHelp
 bne !close+
 lda titleChoice
 bne titleStart
 lda #$ff                 // Room phase zero also opens the departure.
 sta homeLight
 jmp startDeparture
!close:
 lda #0
!help:
 sta titleHelp
titleRefresh:
 // Keep phase zero for the sleeping Ami RRB. Only a selection change
 // needs another 24-row transfer. POND and CRADLE use identical offsets.
 lda #0
 sta homeLight
 jsr homeRest
 ldx titleHelp
 bne !page+
 ldx titleChoice
!page:
 lda #$81
 sta cellarRows+2
 lda #((TITLE_MAP >> 16) & 15)
 jsr roomMap
 lda titleHelp
 bne !done+
 ldx gameMode
 beq !done+
 lda modeRows-1,x
 sta modeJob+9
 lda modePages-1,x
 sta modeJob+10
 CacheRun(modeJob)
!done:
 rts
.const MODE_MAP = TITLE_MAP+7*1920
modeRows: .byte <MODE_MAP,<(MODE_MAP+80)
modeJob: FromAttic(MODE_MAP,CELLAR_ROW+20*PITCH,80)
modePages: .byte >MODE_MAP,>(MODE_MAP+80)

titleStart:
 ldx #0
 stx titleHelp
 stx titleChoice
 jmp startWorld
titleEnd:
.if (titleEnd > diskMusic) { .error "Title overlaps music backup" }
.segment Default
