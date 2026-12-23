// Stage 5a. Mixer layout from ShooterMega65 Stage 19 and WorldFight65
// Stage 5. Each side has three pitched parts, two drums and one FX voice.
// DMA start latch order from Vyper_for_Mega65 Stage 10a6 audio core.
// The player runs on the PAL frame, independently of Ami's simulation.
#import "../build/gen/audio.inc"
.const AUDIO_BANK = $8040000
.const AUDIO_BACKUP = $8240000
.const SONG_BEGIN = $4000
.const MUSIC_STRIDE = 40
.const SONG_END = SONG_BEGIN+1200*MUSIC_STRIDE
.label sidRow = $bf40
.label savedAudio = sidRow+MUSIC_STRIDE
.if (CW_LEN_AUDIO != SONG_END || SONG_END > $ffff || HISS_END > $ffff || MEOW_START != $c000 || HISS_START != MEOW_END) { .error "Audio payload overflow" }
.if (sidRow < riseSlope+2*CW_ROOMS || savedAudio+15 > $c000) { .error "Music row overlaps actors or PCM" }

// Physical chip RAM under the CPU's ROM and I/O mappings. The F018A
// bank bytes never set the I/O bit. Keep BASIC's original contents.
audioSave: LdJob($c000,AUDIO_BACKUP,$4000)
audioInstall: FromAttic(AUDIO_BANK,$c000,$4000)
audioRestore: FromAttic(AUDIO_BACKUP,$c000,$4000)
musicJob: FromAttic(AUDIO_BANK+SONG_BEGIN,sidRow,MUSIC_STRIDE)
.label songPos = musicJob+9
musicOff: .byte 0
musicPhase: .byte 0
sampleRequest: .byte 0
hissLock: .byte 0
effectPitch: .byte 0
effectBend: .byte 0

clearSids:
 lda #0
 ldx #24
!zero:
 .for (var c=0; c<4; c++) {
 sta $d400+32*c,x
 }
 dex
 bpl !zero-
 rts

audioInit:
 jsr clearSids
 sta musicOff
 sta musicPhase
 sta sampleRequest
 sta hissLock
 sta songPos
 lda #>SONG_BEGIN
 sta songPos+1
 lda $d711
 sta savedAudio+13
 lda $d71c
 sta savedAudio+14
 lda $d720
 sta savedAudio
 lda #2
 sta $d720
 ldx #12
!save:
 lda $d720,x
 sta savedAudio,x
 dex
 bne !save-
 CacheRun(audioSave)
 CacheRun(audioInstall)
 lda savedAudio+13
 and #8
 ora #$80
 sta $d711
 // Keep the user's output routing. No writes to the mixer or POT X.
 lda #8
 sta $d418
 sta $d458
 lda #10
 sta $d438
 sta $d478
 ldx #2
!envelope:
 ldy voiceOffset,x
 lda attacks,x
 sta $d425,y
 sta $d465,y
 lda drumAD,x
 sta $d405,y
 sta $d445,y
 dex
 bpl !envelope-
 rts
voiceOffset: .byte 0,7,14
attacks: .byte $15,$17,$08
drumAD: .byte $04,$02,$05

audioExit:
 jsr clearSids
 lda #2
 sta $d720
 lda #0
 sta $d729
 sta $d71c
 CacheRun(audioRestore)
 // Restore the address in ascending order, with bank last, while stopped.
 ldx #1
!restore:
 lda savedAudio,x
 sta $d720,x
 inx
 cpx #13
 bne !restore-
 lda savedAudio+14
 sta $d71c
 lda savedAudio+13
 sta $d711
 lda savedAudio
 sta $d720
 rts

requestMeow:
 lda #1
 bne !queue+
requestHiss:
 lda #2
!queue:
 sta sampleRequest
 rts

// One-shot signed mono. Hardware latches the full position on D72C.
// Trigger on an event only, with no polling or wait for completion.
playCall:
 ldx sampleRequest
 beq !done+
 lda #0
 sta sampleRequest
 bit $d711
 bpl !done+
 dex
 lda #2
 sta $d720
 lda #0
 sta $d729
 sta $d71c
 lda callLo,x
 sta $d721
 sta $d72a
 lda callHi,x
 sta $d722
 sta $d72b
 lda #0
 sta $d723
 sta $d72c
 lda endLo,x
 sta $d727
 lda endHi,x
 sta $d728
 lda rateLo,x
 sta $d724
 lda rateHi,x
 sta $d725
 lda #0
 sta $d726
 lda callLevel,x
 sta $d729
 sta $d71c
 lda #$82
 sta $d720
!done:
 rts
callLo: .byte <MEOW_START,<HISS_START
callHi: .byte >MEOW_START,>HISS_START
endLo: .byte <MEOW_END,<HISS_END
endHi: .byte >MEOW_END,>HISS_END
rateLo: .byte <MEOW_STEP,<HISS_STEP
rateHi: .byte >MEOW_STEP,>HISS_STEP
callLevel: .byte 192,119

// Pause only the score. Voice one on SIDs 1 and 3 belongs to gameplay.
switchMusic:
 lda musicOff
 eor #1
 sta musicOff
 beq !done+
 lda #0
 ldx #9
!gate:
 ldy sidOffset,x
 sta $d404,y
 dex
 bpl !gate-
!done:
 rts

audioTick:
 lda hissLock
 beq !+
 dec hissLock
!:
 jsr playCall
 lda musicOff
 bne !done+
 lda musicPhase
 eor #1
 sta musicPhase
 beq !done+
 CacheRun(musicJob)
 ldx #9
!voice:
 ldy sidOffset,x
 txa
 pha
 lda rowOffset,x
 tax
 lda sidRow,x
 sta $d400,y
 lda sidRow+1,x
 sta $d401,y
 lda sidRow+2,x
 sta $d403,y
 lda sidRow+3,x
 sta $d406,y
 lda sidRow+4,x
 sta $d404,y
 pla
 tax
 dex
 bpl !voice-
 clc
 lda songPos
 adc #MUSIC_STRIDE
 sta songPos
 bcc !check+
 inc songPos+1
!check:
 cmp #<SONG_END
 bne !done+
 lda songPos+1
 cmp #>SONG_END
 bne !done+
 lda #<SONG_BEGIN
 sta songPos
 lda #>SONG_BEGIN
 sta songPos+1
!done:
 rts
sidOffset: .byte $20,$27,$2e,$60,$67,$6e,$07,$47,$0e,$4e
rowOffset: .byte 0,5,10,15,20,25,30,30,35,35

// Existing call sites pass a pitch in A. Keep X and Y for the collision
// loops. A six-frame effect always leaves the ten music voices alone.
beep:
 sta effectPitch
 sta $d401
 sta $d441
 lda #$10
 sta $d404
 sta $d444
 lda #$83
 sta $d406
 sta $d446
 lda #$11
 sta $d404
 lda effectPitch
 cmp #76                     // Falling object hits the landing
 beq !break+
 cmp #19
 bcs !pitched+
 // Paw, impact and warning use noise in the second ear.
 cmp #10
 bne !noise+
 lda #$32                    // Short and light on repeated swings
 sta $d406
 sta $d446
!noise:
 lda #$81
 sta $d444
 lda #$ff
 bne !bend+
!break:
 lda #$81
 sta $d444
 lda #$f6
 bne !bend+
!pitched:
 lda #6
 sta $d443
 lda #$41
 sta $d444
 lda #3
!bend:
 sta effectBend
 lda #6
 sta sound
 rts

stepEffect:
 lda sound
 beq !done+
 dec sound
 bne !sweep+
 lda #$10
 sta $d404
 sta $d444
 rts
!sweep:
 lda effectPitch
 cmp #2
 bcc !done+
 clc
 adc effectBend
 sta effectPitch
 sta $d441
 lda sound
 cmp #3
 bne !done+
 lda effectBend
 bmi !short+
 // Let the pickup chime answer its first note with an open fifth.
 lda effectPitch
 cmp #52
 bcc !pitch+
 lsr
 clc
 adc effectPitch
 bne !pitch+
!short:
 lda #$80
 sta $d444
 lda effectPitch
!pitch:
 sta $d401
!done:
 rts
