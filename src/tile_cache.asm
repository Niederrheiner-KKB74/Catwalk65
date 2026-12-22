// A world cell (x,y) uses slot (x mod CACHE_COLS)*32 + y mod 32.
// Store the current rectangle in chip RAM. New rows and columns come
// directly from Attic RAM, with no disk access after startup.
.const RING_BYTES = CACHE_COLS*2
.label projection = SCRATCH
.if (ATLAS != $40000 || CACHE_COLS < 41 || CW_ROWS != 96) { .error "Check ring geometry" }
.if (ATLAS + CACHE_COLS*32*64 > LOOT || FONT+64*64 > WORLD) { .error "Cache overlaps pinned glyphs" }
.if (WORLD+32*PROJ_BYTES > BACKDROP) { .error "Projection overflow" }

// Use the same enhanced F018A layout as the checked Stage 2 loader.
.macro FromAttic(source,dest,count) {
 .byte $0a,$80,source>>20,$81,0,0,0
 .word count,source & $ffff
 .byte (source>>16) & 15
 .word dest & $ffff
 .byte dest>>16
 .word 0
}
.macro CacheRun(jobAddr) {
 lda #>jobAddr
 sta $d701
 lda #<jobAddr
 sta $d705
}

initCache:
 // Run once, after KERNAL I/O. A new round invalidates the viewport.
 // RUN after returning to BASIC reuses the loaded PRG and descriptors.
 lda #0
 sta ringRow
 sta tileLoads
 sta tileLoads+1
 lda #<WORLD
 sta projectDst
 lda #>WORLD
 sta projectDst+1
 CacheRun(fontJob)
 jsr initLootFrames
 CacheRun(lootJob)
 CacheRun(iconJob)
 // Both copies of each projection row are identical. A row DMA can
 // cross the wrap without splitting the transfer or copying pixels.
!row:
 lda ringRow
 ldx #>(ATLAS >> 6)
 ldy #0
!cell:
 sta projection,y
 sta projection+RING_BYTES,y
 pha
 txa
 sta projection+1,y
 sta projection+RING_BYTES+1,y
 pla
 clc
 adc #32
 bcc !+
 inx
!:
 iny
 iny
 cpy #RING_BYTES
 bne !cell-
 CacheRun(projectJob)
 clc
 lda projectDst
 adc #PROJ_BYTES
 sta projectDst
 bcc !+
 inc projectDst+1
!:
 inc ringRow
 lda ringRow
 cmp #32
 bne !row-
 rts

// A pan can add a single column and multiple rows in one frame.
// On a reset or teleport the same code fills the complete rectangle.
cacheWindow:
 lda byteX+1
 tax
 lda byteX
!mod:
 cpx #0
 bne !sub+
 cmp #RING_BYTES
 bcc !found+
!sub:
 sec
 sbc #RING_BYTES
 bcs !mod-
 dex
 jmp !mod-
!found:
 sta ringByte
 ldx #82
 lda byteX+1
 cmp cacheLast
 bne !width+
 lda byteX
 cmp #<(CAMERA_MAX/4)
 bne !width+
 ldx #80
!width:
 stx mapCount
 // In overlapping rows fetch nothing, the left or right edge,
 // or a full row according to the horizontal displacement.
 lda #0
 sta edgeOffset
 sta edgeBytes
 sec
 lda byteX
 sbc cached
 tax
 lda byteX+1
 sbc cached+1
 beq !positive+
 cmp #$ff
 bne !full+
 cpx #$fe
 beq !one+
 bne !full+
!positive:
 cpx #0
 beq !begin+
 cpx #2
 bne !full+
 lda mapCount
 cmp #80
 beq !begin+
 lda #80
 sta edgeOffset
!one:
 lda #2
 bne !length+
!full:
 lda mapCount
!length:
 sta edgeBytes
!begin:
 lda tileY
 sta worldRow
 clc
 adc #25
 cmp #CW_ROWS
 bcc !limit+
 lda #(CW_ROWS-1)
!limit:
 sta lastRow
 lda #<(PAGE+PITCH+2*STREET_SLOT)
 sta mapDst
 lda #>(PAGE+PITCH+2*STREET_SLOT)
 sta mapDst+1
!row:
 inc worldRow
 jsr fillRow
 // Project the same physical cells into the actor-free page.
 lda worldRow
 and #31
 tax
 lda rowStartLo,x
 clc
 adc ringByte
 sta mapSrc
 lda rowStartHi,x
 adc #0
 sta mapSrc+1
 CacheRun(mapJob)
 clc
 lda mapDst
 adc #PITCH
 sta mapDst
 bcc !+
 inc mapDst+1
!:
 lda worldRow
 cmp lastRow
 bne !row-
 rts

fillRow:
 lda worldRow
 sec
 sbc cachedY
 beq !new+
 cmp #26
 bcs !new+
 lda edgeBytes
 bne !strip+
 rts
!strip:
 sta indexJob+7
 lda edgeOffset
 jmp !offset+
!new:
 lda mapCount
 sta indexJob+7
 lda #0
!offset:
 tax
 clc
 adc ringByte
 cmp #RING_BYTES
 bcc !slot+
 sbc #RING_BYTES
!slot:
 sta slotByte
 // Each 48 KiB stream holds 24 complete 2048-byte rows.
 // Row starts are bank-aligned. Skip the backdrop and collision banks.
 txa
 clc
 adc byteX
 sta indexSrc
 lda byteX+1
 adc #0
 sta indexSrc+1
 lda trailBank
 beq !street+
 sta indexSrc+2
 // Rows 48..95 share the gameplay bank. For the upper 16 rows
 // switch to its companion four banks higher. All sky uses row 32.
 lda worldRow
 sec
 sbc #TRAIL_START_ROW
 bcs !row+
 ldx trailBank
 inx
 inx
 inx
 inx
 stx indexSrc+2
 adc #16
 bcs !row+
 lda #0
!row:
 asl
 asl
 ora indexSrc+1
 sta indexSrc+1
 jmp !read+
!street:
 lda worldRow
 ldx #0
!bank:
 cmp #24
 bcc !inside+
 sbc #24
 inx
 bne !bank-
!inside:
 asl
 asl
 asl
 ora indexSrc+1
 sta indexSrc+1
 lda mapBanks,x
 sta indexSrc+2
!read:
 CacheRun(indexJob)

 // Split the 11-bit cache slot into the bank, page and byte for DMA.
 lda worldRow
 and #3
 ror
 ror
 ror
 and #$c0
 sta fetchDst
 lda worldRow
 and #31
 lsr
 lsr
 sta rowPage
 ldy #0
!cell:
 lda slotByte
 asl
 asl
 ora rowPage
 sta fetchDst+1
 lda #4
 adc #0
 sta fetchDst+2
 // The 13-bit offset from $1000 in the low bits of the logical word identify a tile in Attic RAM.
 lda SCRATCH,y
 ror
 ror
 ror
 and #$c0
 sta fetchSrc
 lda SCRATCH+1,y
 sec
 sbc #16
 sta fetchSrc+2
 lda SCRATCH,y
 lsr fetchSrc+2
 ror
 lsr fetchSrc+2
 ror
 sta fetchSrc+1
 CacheRun(fetchJob)
 inc tileLoads
 bne !+
 inc tileLoads+1
!:
 lda slotByte
 clc
 adc #2
 cmp #RING_BYTES
 bcc !+
 lda #0
!:
 sta slotByte
 iny
 iny
 cpy indexJob+7
 bne !cell-
 rts

ringRow: .byte 0
edgeOffset: .byte 0
edgeBytes: .byte 0
worldRow: .byte 0
lastRow: .byte 0
rowPage: .byte 0
ringByte: .byte 0
slotByte: .byte 0
tileLoads: .word 0
projectJob:
 .byte $0a,0,0
 .word PROJ_BYTES,projection
 .byte 0
projectDst: .word WORLD & $ffff
 .byte WORLD >> 16
 .word 0
fontJob: FromAttic($8000000,FONT,64*64)
lootJob: FromAttic(LOOT_SOURCE,LOOT,LOOT_BYTES)
iconJob: FromAttic(LOOT_SOURCE+LOOT_BYTES,ICONS,ICON_BYTES)
mapBanks: .byte 0,1,4,5
indexJob: FromAttic($8200000,SCRATCH,2)
fetchJob: FromAttic($8000000,ATLAS,64)
.label indexSrc = indexJob+9
.label fetchSrc = fetchJob+9
.label fetchDst = fetchJob+12
