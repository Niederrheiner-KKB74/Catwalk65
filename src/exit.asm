// Stage 2f. Based on WorldFight65 Stage 10 and ShooterMega65 Stage 19,
// src/system.asm. The game leaves BASIC's screen, colour RAM, memory map,
// B and Z alone. Poll at the top level, so the original SYS return address
// is already on top of the stack when we jump to exit_to_basic.

.const EXIT_QUEUE = $d610
.const EXIT_COLOURS = 60
.label savedPalette = $b500
.label savedVic = savedPalette + 3*EXIT_COLOURS

// Restore in descending index order. Keep HOTREG disabled until the
// legacy controls and all the precise display registers have been restored.
exitVicOffsets:
 .byte $5d,$11,$15,$16,$20,$21,$30,$31
 .byte $48,$49,$4a,$4b,$4c,$4d,$4e,$4f
 .byte $51,$54,$58,$59,$5a,$5b,$5c,$5e
 .byte $60,$61,$62,$63,$64,$65,$70,$7a,$7b
.const EXIT_VIC_COUNT = *-exitVicOffsets
.label savedPort = savedVic + EXIT_VIC_COUNT
.label savedDir = savedPort + 1
.label savedFa = savedDir + 1
.label savedFb = savedFa + 1
.if (savedPalette < PAGE+PAGE_BYTES || savedFb >= $c000) { .error "BASIC state overlaps game data" }

// After all KERNAL calls, with IRQs masked and VIC-IV I/O enabled.
system_save:
 lda $fa
 sta savedFa
 lda $fb
 sta savedFb
 lda $dc00
 sta savedPort
 lda $dc02
 sta savedDir
 ldx #(EXIT_VIC_COUNT-1)
!save:
 ldy exitVicOffsets,x
 lda $d000,y
 sta savedVic,x
 dex
 bpl !save-
 // Bit 7 reads the live raster, not BASIC's raster compare latch.
 lda savedVic+1
 and #$7f
 sta savedVic+1
 lda $d070
 and #$3f
 sta $d070
 ldx #(EXIT_COLOURS-1)
!savePal:
 .for (var c=0; c<3; c++) {
 lda $d100+c*256,x
 sta savedPalette+c*EXIT_COLOURS,x
 }
 dex
 bpl !savePal-
 // Discard input left by the loader.
exit_drain:
 lda EXIT_QUEUE
 beq !+
 sta EXIT_QUEUE
 bne exit_drain
!: rts

// Carry set only for ASCII X or x. M returns to the single title.
poll_exit:
 lda EXIT_QUEUE
 beq !done+
 sta EXIT_QUEUE
#if !AUDIO_TEST_KEYS
 bit titleHelp
 bpl !+
 jmp bookKey
!:
#endif
 cmp #$31
 bcc !letter+
 cmp #$35
 bcs !letter+
 ldx state
 bne poll_exit
 and #7
 sta selectWorld
 jmp poll_exit
!letter:
 and #$df
// Build the old sound audition panel only for internal comparisons.
#if AUDIO_TEST_KEYS
 cmp #$42                     // B compares mixes in the yard and street
 bne !+
 jsr compareMix
 jmp poll_exit
!:
#endif
 cmp #$53                     // S toggles the score, keeping effects
 bne !preview+
 jsr switchMusic
 jmp poll_exit
!preview:
 ldx state
 bne pollMenu
#if AUDIO_TEST_KEYS
 cmp #$41                     // A and F audition the two cat calls at home
 bne !hiss+
 jsr requestMeow
 jmp poll_exit
!hiss:
 cmp #$46
 bne !birds+
 jsr requestHiss
 jmp poll_exit
#else
 jmp titleKey
#endif
pollMenu:
 cmp #$4d                     // M returns to the title without a disk read
 bne !+
 ldx state
 bne !menu+
 ldx homeMode
 cpx #2
 beq !menu+
 ldx titleHelp
 bne !menu+
 ldx titleChoice
 beq poll_exit
!menu:
 stx menuRequest
 bne poll_exit
!:
 cmp #$58
 bne poll_exit
 rts
!done:
 clc
 rts

#if AUDIO_TEST_KEYS
!birds:
 // V birds, G scenery, T land animals. Select the corresponding DMA
 // request slot and wrap each group independently on its final cue.
 ldx #2
!find:
 cmp auditionKey,x
 beq !play+
 dex
 bpl !find-
 jmp titleKey
!play:
 lda previewBird,x
 sta birdRequest,x
 cmp lastCue,x
 bcc !+
 lda firstCueMinusOne,x
!:
 clc
 adc #1
 sta previewBird,x
 jmp poll_exit
auditionKey: .byte $56,$47,$54
firstCueMinusOne: .byte 2,7,11
lastCue: .byte 7,11,16
previewBird: .byte 3
previewScene: .byte 8
previewAnimal: .byte 12
#endif
exit_to_basic:
 jsr audioExit
 // X is matrix key 23. Wait for key-up using the direct keyboard
 // matrix, independent of a joystick held on either port.
 lda $d614
 pha
 lda #2
 sta $d614
!release:
 jsr exit_drain
 lda $d613
 bpl !release-
 pla
 sta $d614
!border:
 lda $d012
 cmp #248
 bne !border-
 lda #0
 sta $d011
 jsr restoreCards
 jsr restoreLoader
 lda #0
 sta $d070
 ldx #(EXIT_COLOURS-1)
!palette:
 .for (var c=0; c<3; c++) {
 lda savedPalette+c*EXIT_COLOURS,x
 sta $d100+c*256,x
 }
 dex
 bpl !palette-
 ldx #(EXIT_VIC_COUNT-1)
!restore:
 ldy exitVicOffsets,x
 lda savedVic,x
 sta $d000,y
 dex
 bne !restore-
 lda savedVic
 and #$7f
 sta $d05d
 lda savedVic
 sta $d05d
restoreIO:
 lda savedPort
 sta $dc00
 lda savedDir
 sta $dc02
 lda savedFa
 sta $fa
 lda savedFb
 sta $fb
 jsr exit_drain
 lda #0
 tax
 tay
 cli
 rts
