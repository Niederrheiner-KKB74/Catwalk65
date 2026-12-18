// Stage 2e. Each of the 48 column slots owns 32 consecutive FCM tiles.
// A column tag protects every resident row during vertical scrolling.
// Logical words remain in Attic RAM. Only changed slots fetch 64 bytes.
.const COL_TAGS = $a300
.const TILE_TAGS = $9700
.const RING_BYTES = CACHE_COLS*2
.const LAST_WINDOW = CW_ROOMS*40-CACHE_COLS
.label projection = SCRATCH
.if (ATLAS != $40000 || CACHE_COLS != 48 || CW_ROWS != 33) { .error "Check ring geometry" }
.if (ATLAS + CACHE_COLS*32*64 != FONT || FONT+62*64 != FISH) { .error "Cache overlaps pinned glyphs" }
.if (FISH + CW_FISH_COUNT*64 > WORLD || WORLD+32*PROJ_BYTES > $60000) { .error "Projection overflow" }
.if ($8000+CW_LEN_ACTORS > TILE_TAGS || TILE_TAGS+CACHE_COLS*64 != COL_TAGS || COL_TAGS+$100 > $a400) { .error "Tag overlap" }
.if (CW_FISH_FIRST < 62 || (CW_FISH_FIRST+CW_FISH_COUNT)*64 > CW_LEN_GFX) { .error "Invalid pinned fish" }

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
 // Run once, after KERNAL I/O. Restarting a round keeps all valid tags.
 // RUN after returning to BASIC reuses the loaded PRG and descriptors.
 lda #0
 sta ringRow
 sta columnLoads
 sta columnLoads+1
 sta tileLoads
 sta tileLoads+1
 lda #<WORLD
 sta projectDst
 lda #>WORLD
 sta projectDst+1
 lda #$ff
 ldx #0
!invalidate:
 .for(var page=0;page<13;page++){
 sta TILE_TAGS+256*page,x
 }
 inx
 bne !invalidate-
 CacheRun(fontJob)
 CacheRun(fishJob)
 // Both copies of each projection row are identical. A row DMA can
 // cross slot 47 -> 0 without splitting the transfer or copying pixels.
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

// The visible 41 columns fit inside a clamped 48-column window.
// Bias the spare columns three to the left and four to the right.
// byteX is twice the first visible world column, up to 560.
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
 lda byteX+1
 lsr
 sta worldCol+1
 lda byteX
 ror
 sta worldCol
 // Find the number of columns to the left of the visible edge.
 ldy #3
 lda worldCol+1
 bne !right+
 lda worldCol
 cmp #3
 bcs !right+
 tay
 jmp !position+
!right:
 lda worldCol+1
 cmp #>(LAST_WINDOW+3)
 bcc !position+
 bne !clamp+
 lda worldCol
 cmp #<(LAST_WINDOW+3)
 bcc !position+
!clamp:
 lda worldCol
 sec
 sbc #<LAST_WINDOW
 tay
!position:
 sty beforeView
 sec
 lda worldCol
 sbc beforeView
 sta worldCol
 bcs !+
 dec worldCol+1
!:
 tya
 asl
 sta beforeView
 sec
 lda ringByte
 sbc beforeView
 bcs !+
 adc #RING_BYTES
!:
 tax
 lda #CACHE_COLS
 sta pendingCols
!next:
 lda COL_TAGS,x
 cmp worldCol
 bne !miss+
 lda COL_TAGS+1,x
 cmp worldCol+1
 beq !hit+
!miss:
 stx slotByte
 jsr loadColumn
 ldx slotByte
 // Publish the new owner only after all 32 cells are ready.
 lda worldCol
 sta COL_TAGS,x
 lda worldCol+1
 sta COL_TAGS+1,x
!hit:
 inc worldCol
 bne !+
 inc worldCol+1
!:
 inx
 inx
 cpx #RING_BYTES
 bcc !+
 ldx #0
!:
 dec pendingCols
 bne !next-
 rts

loadColumn:
 inc columnLoads
 bne !+
 inc columnLoads+1
!:
 // Skip map row zero, which is permanently behind the HUD.
 lda worldCol
 asl
 sta indexSrc
 lda worldCol+1
 rol
 sta indexSrc+1
 clc
 lda indexSrc
 adc #<ROW_BYTES
 sta indexSrc
 lda indexSrc+1
 adc #>ROW_BYTES
 sta indexSrc+1
 // X = twice the ring slot. Each column spans $800 bytes of chip
 // graphics and 64 bytes of logical tile tags. Neither crosses a bank.
 txa
 asl
 asl
 sta fetchDst+1
 lda #4
 adc #0
 sta fetchDst+2
 txa
 lsr
 lsr
 lsr
 clc
 adc #>TILE_TAGS
 sta $fb
 txa
 asl
 asl
 asl
 asl
 asl
 sta $fa
 lda #0
 sta fetchDst
 tay
!row:
 CacheRun(indexJob)
 lda ($fa),y
 cmp sourceWord
 bne !miss+
 iny
 lda ($fa),y
 cmp sourceWord+1
 beq !hit+
 dey
!miss:
 // Convert the original $1000-based logical ID to a byte offset.
 lda sourceWord
 sta ($fa),y
 ror
 ror
 ror
 and #$c0
 sta fetchSrc
 iny
 lda sourceWord+1
 sta ($fa),y
 and #3
 sta fetchSrc+1
 lda sourceWord
 lsr fetchSrc+1
 ror
 lsr fetchSrc+1
 ror
 sta fetchSrc+1
 CacheRun(fetchJob)
 inc tileLoads
 bne !hit+
 inc tileLoads+1
!hit:
 clc
 lda indexSrc
 adc #<ROW_BYTES
 sta indexSrc
 lda indexSrc+1
 adc #>ROW_BYTES
 sta indexSrc+1
 clc
 lda fetchDst
 adc #64
 sta fetchDst
 bcc !+
 inc fetchDst+1
!:
 iny
 cpy #64
 bne !row-
 rts

columnLoads: .word 0
tileLoads: .word 0
ringRow: .byte 0
ringByte: .byte 0
beforeView: .byte 0
slotByte: .byte 0
pendingCols: .byte 0
worldCol: .word 0
sourceWord: .word 0
projectJob:
 .byte $0a,0,0
 .word PROJ_BYTES,projection
 .byte 0
projectDst: .word WORLD & $ffff
 .byte WORLD >> 16
 .word 0
fontJob: FromAttic($8000000,FONT,62*64)
fishJob: FromAttic($8000000+CW_FISH_FIRST*64,FISH,CW_FISH_COUNT*64)
indexJob: FromAttic($8200000,sourceWord,2)
fetchJob: FromAttic($8000000,ATLAS,64)
.label indexSrc = indexJob+9
.label fetchSrc = fetchJob+9
.label fetchDst = fetchJob+12
