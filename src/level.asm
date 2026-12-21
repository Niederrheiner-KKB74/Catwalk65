// Stage 4d11. CWLV v5, mirrored by tools/level_format.py. No pointer or
// DMA address comes from disk. Use the same WZ byte reader and channel
// cleanup as the members, including on premature EOI during the header.
requestedLevel: .byte 1
currentLevel:   .byte 1
levelPrefix:
    .byte $43,$57,$4c,$56, 5,0, LEVEL_SLOTS,3   // CWLV, version, id, slots, CORE ABI
    .word CW_COLS*8,CW_ROWS*8
    .byte CW_ROOMS,2*CW_ROOMS,ITEM_COUNT,1
.if (*-levelPrefix != 16 || levelSum+2-levelHeader != LEVEL_SIZE || LEVEL_SIZE != 452) { .error "CWLV header layout" }
.if (vineX != levelRecords || pickupFirst != levelRecords+96 || fishX != levelRecords+158 || ratStart != patrolData || foeKind+32 != patrolData+320) { .error "CWLV gameplay layout" }

readLevelHeader:
    lda requestedLevel
    sta levelPrefix+5
    lda #<LEVEL_SIZE
    sta wz_input
    lda #>LEVEL_SIZE
    sta wz_input+1
    lda #<levelHeader
    sta lvStore+1
    lda #>levelHeader
    sta lvStore+2
    lda #0
    sta ld_sum
    sta ld_sum+1
lvRead:
    jsr wz_get
lvStore:
    sta levelHeader
    clc
    adc ld_sum
    sta ld_sum
    bcc !+
    inc ld_sum+1
!:  inc lvStore+1
    bne !+
    inc lvStore+2
!:  lda wz_input+1
    bne lvRead
    lda wz_input
    cmp #2
    bne lvRead
    jsr wz_get
    sta levelSum
    jsr wz_get
    sta levelSum+1
    cmp ld_sum+1
    bne lvBad
    lda levelSum
    cmp ld_sum
    beq !valid+
lvBad:
    lda #2
    sta ld_bad_size
    jmp wz_error
!valid:
    ldx #15
!prefix:
    lda levelHeader,x
    cmp levelPrefix,x
    bne lvBad
    dex
    bpl !prefix-
    ldx #3
!library:
    lda levelLibrary,x
    cmp libraryID,x
    bne lvBad
    dex
    bpl !library-
    jsr checkLevelSizes
    jsr checkVines
    jsr checkItems
    jsr checkPatrols

    // Eight entries in engine order. Copy only raw size, checksum and
    // packed size into the last six bytes of each trusted descriptor.
    ldx #0
    ldy #(LD_STRIDE-6)
    lda #1
    sta lvSlot
!entry:
    lda levelDirectory,x
    cmp lvSlot
    bne lvBad
    lda levelDirectory+6,x
    bne !copy+
    lda levelDirectory+5,x
    cmp #8
    bcc lvBad
!copy:
    .for (var j=0; j<6; j++) {
        lda levelDirectory+1+j,x
        sta ld_level_table+j,y
    }
    txa
    clc
    adc #LEVEL_ENTRY
    tax
    tya
    clc
    adc #LD_STRIDE
    tay
    inc lvSlot
    cpx #(LEVEL_SLOTS*LEVEL_ENTRY)
    bne !entry-
    rts
lvSlot: .byte 0

// A local bank holds 1..1023 cells. The shared banks and backdrop
// have fixed sizes in the trusted CORE descriptors.
.label lvSize = levelDirectory+1
checkLevelSizes:
    lda lvSize
    and #63
    bne lvSizeBad
    lda lvSize
    ora lvSize+1
    beq lvSizeBad
    lda lvSize+LEVEL_ENTRY
    and #63
    bne lvSizeBad
    lda lvSize+LEVEL_ENTRY
    ora lvSize+LEVEL_ENTRY+1
    beq lvSizeBad
    .for (var i=2; i<=5; i++) {
        CheckFixed(i, CW_LEN_MAP)
    }
    CheckFixed(6, CW_LEN_COL)
    CheckFixed(7, CW_LEN_LOOT)
    rts
lvSizeBad:
    jmp lvBad

.macro CheckFixed(index, bytes) {
    lda lvSize+index*LEVEL_ENTRY
    cmp #<bytes
    bne lvSizeBad
    lda lvSize+index*LEVEL_ENTRY+1
    cmp #>bytes
    bne lvSizeBad
}

// Reject out-of-range IDs before material can index a strip.
// CMP leaves carry clear on success, set on either error path.
checkCollisionStrips:
    ldx #0
!first:
    lda collisionIndex,x
    cmp #STRIP_COUNT
    bcs !done+
    inx
    bne !first-
    ldx #127
!tail:
    lda collisionIndex+256,x
    cmp #STRIP_COUNT
    bcs !done+
    dex
    bpl !tail-
!done:
    rts

checkVines:
    ldx #(CW_ROOMS-1)
!lane:
    lda vineX,x
    ora vineTop,x
    ora vineBottom,x
    and #7
    bne !bad+
    lda vineXHi,x
    lsr
    sta lvSlot
    bcc !+
    lda vineX,x
    cmp #233                     // 24 pixels must fit in this section.
    bcs !bad+
!:  cpx lvSlot
    bne !bad+
    lda vineTopHi,x
    bne !+
    lda vineTop,x
    cmp #24
    bcc !bad+
!:  lda vineBottomHi,x
    cmp #3
    bcs !bad+
    lda vineTop,x
    cmp vineBottom,x
    lda vineTopHi,x
    sbc vineBottomHi,x
    bcs !bad+
    dex
    bpl !lane-
    rts
!bad:
    jmp lvBad

// A strictly ascending chain cannot loop. Each entry must belong to
// its section, so counting all 46 visits also proves full coverage.
checkItems:
    lda #0
    sta lvVisits
    ldy #(CW_ROOMS-1)
!section:
    sty lvSlot
    ldx pickupFirst,y
!item:
    cpx #$ff
    beq !next+
    cpx #ITEM_COUNT
    bcs !bad+
    lda fishX,x
    ora fishY,x
    and #7
    bne !bad+
    lda fishXHi,x
    lsr
    cmp lvSlot
    bne !bad+
    lda fishXHi,x
    lsr
    bcc !+
    lda fishX,x
    cmp #241
    bcs !bad+
!:  lda #8
    cpx #FISH_COUNT
    bcc !+
    lda #16
!:  clc
    adc fishY,x
    lda fishYHi,x
    adc #0
    bcs !bad+
    cmp #3
    bcs !bad+
    inc lvVisits
    txa
    cmp pickupNext,x
    bcs !bad+
    lda pickupNext,x
    tax
    jmp !item-
!next:
    dey
    bpl !section-
    lda lvVisits
    cmp #ITEM_COUNT
    bne !bad+
    rts
!bad:
    jmp lvBad
lvVisits: .byte 0

// Check profile IDs and page parity before accepting the level.
checkPatrols:
    ldx #(2*CW_ROOMS-1)
!foe:
    ldy patrolIDs,x
    cpy #PROFILE_COUNT
    bcs !bad+
    txa
    and #1
    cmp profilePage,y
    bne !bad+
    dex
    bpl !foe-
    rts
!bad:
    jmp lvBad

// The expanded arrays reuse WZ history after the last stream.
expandPatrols:
    ldx #(2*CW_ROOMS-1)
!foe:
    ldy patrolIDs,x
    txa
    sta ratStartHi,x
    sta minXHi,x
    sta maxXHi,x
    lda profileStart,y
    sta ratStart,x
    lda profileLeft,y
    sta minX,x
    lda profileRight,y
    sta maxX,x
    lda profileYHi,y
    sta ratYHi,x
    lda profileY,y
    sta ratY,x
    sta homeY,x
    lda profileKind,y
    sta foeKind,x
    dex
    bpl !foe-
    rts
