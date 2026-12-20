// Stage 4a. CWLV v1, mirrored by tools/level_format.py. No pointer or
// DMA address comes from disk. Use the same WZ byte reader and channel
// cleanup as the members, including on premature EOI during the header.
requestedLevel: .byte 1
currentLevel:   .byte 1
levelPrefix:
    .byte $43,$57,$4c,$56, 1,0, LEVEL_SLOTS,1   // CWLV, version, id, slots, CORE ABI
    .word CW_COLS*8,CW_ROWS*8
    .byte CW_ROOMS,2*CW_ROOMS,ITEM_COUNT,1
.if (*-levelPrefix != 16 || levelSum+2-levelHeader != LEVEL_SIZE || LEVEL_SIZE != 405) { .error "CWLV header layout" }
.if (vineX != levelRecords || pickupFirst != levelRecords+48 || fishX != levelRecords+79 || ratStart != levelRecords+171 || foeKind+16 != levelSum) { .error "CWLV gameplay layout" }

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
    bne lvBad
    ldx #15
!prefix:
    lda levelHeader,x
    cmp levelPrefix,x
    bne lvBad
    dex
    bpl !prefix-
    jsr checkLevelSizes
    jsr checkVines
    jsr checkItems
    jsr checkPatrols

    // Eight entries in engine order. Copy only raw size, checksum and
    // packed size into the last six bytes of each trusted descriptor.
    ldx #0
    ldy #9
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
lvBad:
    lda #2
    sta ld_bad_size
    jmp wz_error
lvSlot: .byte 0

// Each FCM bank starts on a 64 KiB boundary. A nonzero 16-bit
// length, divisible by 64, can describe at most 1,023 cells.
.label lvSize = levelDirectory+1
checkLevelSizes:
    lda lvSize+1
    cmp #$10                     // Bank 0 also supplies 64 font cells.
    bcc lvBad
    ldx #(2*LEVEL_ENTRY)
!bank:
    lda lvSize,x
    and #63
    bne lvBad
    lda lvSize,x
    ora lvSize+1,x
    beq lvBad
    txa
    sec
    sbc #LEVEL_ENTRY
    tax
    bcs !bank-
    lda lvSize+6*LEVEL_ENTRY     // Backdrop directory plus guarded glyphs
    and #63
    bne lvBad
    lda lvSize+6*LEVEL_ENTRY
    cmp #<$1b80
    lda lvSize+6*LEVEL_ENTRY+1
    sbc #>$1b80
    bcc lvBad
    lda #<(ICONS-BACKDROP)
    cmp lvSize+6*LEVEL_ENTRY
    lda #>(ICONS-BACKDROP)
    sbc lvSize+6*LEVEL_ENTRY+1
    bcc lvBad
    CheckFixed(3, CW_LEN_MAP)
    CheckFixed(4, CW_LEN_LOW)
    CheckFixed(5, CW_LEN_COL)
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

// The 48 collision page numbers are absolute chip addresses. Check
// them only after DMA has restored the map and its checksum has passed.
checkCollisionRows:
    ldx #(META_ROWS-1)
!row:
    lda collisionIndex,x
    sec
    sbc #>COLLISION
    cmp #((collisionIndex-COLLISION)/256)
    bcs !done+
    dex
    bpl !row-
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
// its section, so counting all 23 visits also proves full coverage.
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

// V1 keeps one origin per 256-pixel page. A rat advances by two
// pixels and reverses on equality. Charges and dives use low bytes.
checkPatrols:
    ldx #(2*CW_ROOMS-1)
!foe:
    txa
    cmp ratStartHi,x
    bne !bad+
    cmp minXHi,x
    bne !bad+
    cmp maxXHi,x
    bne !bad+
    and #1
    beq !+
    lda maxX,x
    cmp #233
    bcs !bad+
!:  lda minX,x
    ora ratStart,x
    ora maxX,x
    and #1
    bne !bad+
    lda minX,x
    cmp ratStart,x
    bcs !bad+
    lda ratStart,x
    cmp maxX,x
    bcs !bad+
    lda ratYHi,x
    cmp #2
    bne !bad+
    lda ratY,x
    cmp homeY,x
    bne !bad+
    cmp #233
    bcs !bad+
    and #7
    bne !bad+
    lda foeKind,x
    beq !next+
    cmp #DOG
    beq !dog+
    cmp #CROW
    beq !crow+
!bad:
    jmp lvBad
!crow:
    txa
    and #1
    beq !bad-
    lda ratStart,x
    cmp #160
    bne !bad-
    lda ratY,x
    cmp #184
    bne !bad-
    beq !next+
!dog:
    txa
    and #1
    bne !bad-
    lda ratStart,x
    cmp #120
    bne !bad-
    lda ratY,x
    cmp #232
    bne !bad-
!next:
    dex
    bmi !done+
    jmp !foe-
!done:
    rts
