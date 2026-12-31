// Four SID chips and four independent DMA buffers, saved with IRQs off.
// SID layout from ShooterMega65 Stage 19 and WorldFight65 Stage 5.
// DMA address latch order from Vyper_for_Mega65 Stage 10a6.
// The player runs on the PAL frame, independently of Ami's simulation.
.const AUDIO_BANK = $8040000
.const AUDIO_BACKUP = $8240000
.const MUSIC_STRIDE = 24
.const YARD_STRIDE = 17
.const YARD_TUNE = 1400*YARD_STRIDE
.const STREET_STRIDE = 20
.const STREET_TUNE = 1600*STREET_STRIDE
.const CW6_POOL = $5dc0   // $a000..$fdbf of the AUDIO bank
.const GARDEN_SLOT = $7788 // MUSIC34 $8000..$f787 includes CW6 padding
.label sidRow = $bf40
.label savedAudio = sidRow+MUSIC_STRIDE
.if ($7100+YARD_TUNE > $cf00 || STREET_TUNE > $8000) { .error "Full-rate music exceeds its slot" }
.if (STREET_STRIDE >= MUSIC_STRIDE || YARD_STRIDE >= MUSIC_STRIDE) { .error "Invalid full-rate row size" }
.if (CW_LEN_AUDIO != $a000+CW6_POOL || CW_LEN_MUSIC12 <= $cf00 || CW_LEN_MUSIC12 >= $10000 || CW_LEN_MUSIC34 != $8000+GARDEN_SLOT || CW_LEN_MUSIC34 >= $10000) { .error "Audio payload overflow" }
.if (sidRow < riseSlope+2*CW_ROOMS || savedAudio+66 > $c000) { .error "Music row overlaps actors or PCM" }

// F018A jobs use physical RAM with the I/O bit clear. Copy only the
// requested sample, in whole pages, while its audio channel is stopped.
audioSave: LdJob($c000,AUDIO_BACKUP,$4000)
animalSave: LdJob($1400,AUDIO_BACKUP+$4000,$c00)
clipJob: FromAttic(AUDIO_BANK,$c000,256)
audioRestore: FromAttic(AUDIO_BACKUP,$c000,$4000)
animalRestore: FromAttic(AUDIO_BACKUP+$4000,$1400,$c00)
musicJob: FromAttic(AUDIO_BANK+$a000,sidRow,MUSIC_STRIDE)
.label songPos = musicJob+9
musicOff: .byte 0
songId: .byte 0
sampleRequest: .byte 0
birdRequest: .byte 0
sceneRequest: .byte 0
animalRequest: .byte 0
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
 ldx #(hissLock-musicOff)
!clear:
 sta musicOff,x
 dex
 bpl !clear-
 tax
 jsr selectSong
#if AUDIO_TEST_KEYS
 lda #3
 sta previewBird
 lda #8
 sta previewScene
 lda #12
 sta previewAnimal
#endif
 lda $d711
 sta savedAudio+65
 ldx #3
!stop:
 ldy channelOffset,x
 lda $d720,y
 sta savedAudio,y
 lda #2
 sta $d720,y
 lda $d71c,x
 sta savedAudio+61,x
 dex
 bpl !stop-
 ldx #1
!save:
 lda $d720,x
 sta savedAudio,x
 jsr nextAudioReg
 bcc !save-
 CacheRun(audioSave)
 CacheRun(animalSave)
 lda savedAudio+65
 and #8
 ora #$80
 sta $d711
 // Keep system output routing. No writes to the mixer or POT X.
 lda #8
 sta $d418
 sta $d458
 lda #4                     // Independent of the selected music player
 sta $d405
 sta $d445
 lda #8
 sta $d40a                   // Half-width pulse inside the street snare
 sta $d44a
 rts

// X visits offsets 1..12 of each stopped channel in bank-latch order.
// The carry flag marks the end of the last block.
nextAudioReg:
 inx
 txa
 and #15
 cmp #13
 bcc !next+
 inx
 inx
 inx
 inx
 cpx #64
!next:
 rts

audioExit:
 jsr clearSids
 lda #2
 sta $d720
 sta $d730
 sta $d740
 sta $d750
 CacheRun(animalRestore)
 CacheRun(audioRestore)
 // Restore each address in ascending order, with bank last, while stopped.
 ldx #1
!restore:
 lda savedAudio,x
 sta $d720,x
 jsr nextAudioReg
 bcc !restore-
 lda savedAudio+65
 sta $d711
 ldx #3
!start:
 lda savedAudio+61,x
 sta $d71c,x
 ldy channelOffset,x
 lda savedAudio,y
 sta $d720,y
 dex
 bpl !start-
 rts

requestMeow:
 lda #1
 bne !queue+
requestHiss:
 lda #2
!queue:
 sta sampleRequest
 rts

// Preserve X/Y for the actor loops. On simultaneous events the
// attacking bird wins over pigeons and a bridge wins over a ride.
requestPigeon:
 lda birdRequest
 bne !done+
 lda #7
 bne !bird+
requestBird:
 lda worldId
 clc
 adc #2
!bird:
 sta birdRequest
!done:
 rts

bridgeHit:
 lda worldId
 cmp #2
 bcc !wood+
 cmp #4
 bcs !wood+
 lda #9
 bne !scene+
!wood:
 lda #8
 bne !scene+
requestWind:
 lda #10
 bne !ride+
requestClack:
 lda #11
!ride:
 ldy sceneRequest
 bne !done+
!scene:
 sta sceneRequest
!done:
 rts

// One-based cue IDs, one queue per channel. A bank write latches
// the full current address. Leave unrelated channels untouched.
channelOffset: .byte 0,16,32,48
bufferPage: .byte $c0,$e6,$f5,$14
clipMB: .byte $80,$80,$80,$81
clipBank: .byte 4,4,4,8
#import "../build/gen/audio.inc"
.if (flockYHi+16 > clipPage || callLevel+16 > seatX) { .error "Audio tables overlap scenery" }

playCalls:
 ldx #3
!loop:
 lda sampleRequest,x
 bne !+
 jmp !next+
!:
 ldy channelOffset,x
 pha
 lda #0
 sta sampleRequest,x
 lda #2
 sta $d720,y
 lda #0
 sta $d729,y
 sta $d71c,x
 sta $d721,y
 sta $d72a,y
 lda bufferPage,x
 sta clipJob+13
 sta $d722,y
 sta $d72b,y
 lda #0
 sta $d723,y
 sta $d72c,y
 sta $d726,y
 lda clipMB,x
 sta clipJob+2
 lda clipBank,x
 sta clipJob+11
 pla
 stx currentChannel
 tax
 lda clipPage-1,x
 sta clipJob+10
 lda clipPages-1,x
 sta clipJob+8
 CacheRun(clipJob)
 lda endLo-1,x
 sta $d727,y
 lda endHi-1,x
 sta $d728,y
 lda rateLo-1,x
 sta $d724,y
 lda rateHi-1,x
 sta $d725,y
 lda callLevel-1,x
 ldx currentChannel
 sta $d729,y
 sta $d71c,x
 lda #$82
 sta $d720,y
!next:
 dex
 bmi !done+
 jmp !loop-
!done:
 rts
currentChannel: .byte 0

// The title, departure and homecoming share track 0. Bonus rooms
// keep the current world and its position in the score.
// Page-aligned CW6 scores in AUDIO, MUSIC12 and MUSIC34.
cw6Bank: .byte $04,$18,$04,$04,$19
cw6Page: .byte $a0,$00,$b0,$d1,$80

// The row player is only used for B in the courtyards and street.
songRowBank:   .byte 8,9
songRowPage:   .byte $71,0
songRowStride: .byte YARD_STRIDE,STREET_STRIDE
songEndLo: .byte <YARD_TUNE,<STREET_TUNE
songEndHi: .byte >($7100+YARD_TUNE),>STREET_TUNE

// Five AD/SR pairs, SFX attack/decay, filter routing and volume.
// On song changes restore both percussion envelopes, even while muted.
profile: .byte <yardAD,<streetAD
// readProfile patches only the low byte. If a debug build puts the two
// starts on different pages, pad before regAD (its length is yardAD-regAD).
.const AD_SIZE = 13
.if (((*+AD_SIZE) & $ff) > $ff-AD_SIZE) {
 .fill $100-((*+AD_SIZE) & $ff),0
}
regAD:    .byte $25,$26, $2c,$2d, $33,$34, $0c,$0d, $13,$14, $05,$37,$38
yardAD:   .byte $15,$63, $17,$a4, $08,$44, $52,$01, $05,$32, $04,$35,$1a
streetAD: .byte $15,$63, $17,$a4, $08,$44, $02,$61, $05,$32, $04,$35,$1a
.if (yardAD-regAD != AD_SIZE || streetAD-yardAD != AD_SIZE) { .error "Unexpected instrument profile size" }
.if ((yardAD >> 8) != (streetAD >> 8)) { .error "Instrument table starts must share a page" }
selectSong:
 stx songId
 jsr resetMix
startSelection:
 jsr gateMusic
 jsr cw6Init                // Clear FC, pulse widths and gates before changing formats.
 ldx songId
 lda mixRows
 bne !row+
 // Zero stride selects CW6. songPos holds the page-aligned base.
 lda #0
 sta musicJob+7
 sta songPos
 lda cw6Page,x
 sta songPos+1
 rts
!row:
 lda #$81
 sta musicJob+2
 lda songRowBank-2,x
 sta songPos+2
 lda songRowStride-2,x
 sta musicJob+7
 lda profile-2,x
 sta readProfile+1
 ldx #yardAD-regAD-1
!envelope:
 ldy regAD,x
readProfile:
 lda yardAD,x
 sta $d400,y
 sta $d440,y
 dex
 bpl !envelope-
 ldx songId
rewindSong:
 lda #0
 sta songPos
 lda songRowPage-2,x
 sta songPos+1
 rts

switchMusic:
 lda musicOff
 eor #1
 sta musicOff
 beq !done+
gateMusic:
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
 jsr playCalls
 ldx #0
 lda homeMode
 bne !+
 ldx worldId
!:
 cpx songId
 beq !same+
 jsr selectSong
!same:
 lda musicOff
 beq !audible+
 rts
!audible:
 ldx musicJob+7
 bne !rows+
 jmp cw6Tick                 // S freezes the cursors. Next tick writes all 50 registers.
!rows:
 CacheRun(musicJob)
 jsr mixSidRow
 // Byte 2 widens the right pulse in the row players.
 ldx #0
!fullRate:
 ldy fullRateOffset,x
 lda sidRow,x
 sta $d400,y
 cpx #2
 bne !+
 clc
 adc #2
!:
 sta $d440,y
 inx
 cpx musicJob+7
 bcc !fullRate-
 clc
 lda songPos
 adc musicJob+7
 sta songPos
 bcc !check+
 inc songPos+1
!check:
 ldx songId
 cmp songEndLo-2,x
 bne !done+
 lda songPos+1
 cmp songEndHi-2,x
 bne !done+
 jmp rewindSong
!done:
 rts
sidOffset: .byte $20,$27,$2e,$60,$67,$6e,$07,$47,$0e,$4e
fullRateOffset: .byte $20,$21,$23,$26,$24, $2e,$2f,$34,$32, $27,$28,$2d,$2b, $07,$08,$0b,$36
                .byte $0e,$0f,$12
// Existing call sites pass a pitch in A. Keep X and Y for the collision
// loops. Each effect uses only voice 1 on the two effects SIDs.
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
