// Auf Samtpfoten. The measured gate, pitch and noise data are shared
// by both mixes. Only the register copy in sidRow is ever edited.
yardOriginal: .byte 0
yardPulse:    .byte 0
yardPhase:    .byte 0

resetYardMix:
 lda #0
 sta yardOriginal
 sta yardPhase
 sta yardPulse
 sta $d422
 sta $d462
 rts

// Switch at the current position. Do not retrigger any voices.
// On a muted player the first row after S installs the chosen sound.
compareYard:
 lda songId
 cmp #2
 bne !done+
 lda yardOriginal
 eor #1
 sta yardOriginal
!done:
 rts

// Sweep the pulse smoothly across the longer bends. Low and
// high bytes together avoid an audible jump between coarse widths.
// Keep this phase current in both mixes for a live comparison.
mixYardRow:
 lda sidRow+4
 and #1
 beq !release+
 ldx yardPhase
 lda yardWidths,x
 sta yardPulse
 inx
 cpx #32
 bcc !+
 ldx #0
!:
 stx yardPhase
 jmp !profile+
!release:
 lda #0
 sta yardPhase
!profile:
 lda sidRow+2
 and #$70
 tay
 lda sidRow+2
 and #15
 sta sidRow+2
 lda yardOriginal
 beq !new+
 lda #0
 sta $d422
 sta $d462
 lda yardAD
 sta $d425
 sta $d465
 lda yardAD+2
 sta $d42c
 sta $d46c
 lda yardAD+4
 sta $d433
 sta $d473
 rts

!new:
 lda yardPulse
 beq !tone+
 lsr
 lsr
 lsr
 lsr
 sta sidRow+2
 lda yardPulse
 asl
 asl
 asl
 asl
 sta $d422
 sta $d462
!tone:
 // A softer sustained lead, a shorter saw transient and a rounded
 // triangle bass. Retain the measured sustain levels and bends.
 lda sidRow+16
 cmp #24
 bcc !envelopes+
 sec
 sbc #4
 sta sidRow+16
!envelopes:
 // Y contains the three independent flags from the row packer.
 // Clear AD and SR for two silent frames only. Restore AD here and
 // SR in the ordinary full-rate loop before the next gate goes high.
 tya
 and #$10
 beq !lead+
 lda #0
 sta sidRow+3
 beq !leadAD+
!lead:
 lda #$24
!leadAD:
 sta $d425
 sta $d465
 tya
 and #$20
 beq !pluck+
 lda #0
 sta sidRow+7
 beq !pluckAD+
!pluck:
 lda #$04
!pluckAD:
 sta $d433
 sta $d473
 tya
 and #$40
 beq !bass+
 lda #0
 sta sidRow+11
 beq !bassAD+
!bass:
 lda #$16
!bassAD:
 sta $d42c
 sta $d46c
 rts

// 12-bit pulse widths in steps of 16. The normal row writer adds
// $200 on the right, matching the stereo offset in the original.
yardWidths:
 .for (var i=0; i<32; i++) {
    .byte $38 + 4*min(i,32-i)
 }
