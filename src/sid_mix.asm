// Auf Samtpfoten and Gruene Welle. Only the register copy in sidRow is edited.
mixRows:     .byte 0
mixOriginal: .byte 0
mixPulse:    .byte 0
mixPhase:    .byte 0

resetMix:
 lda #0
 sta mixRows
 sta mixOriginal
 sta mixPhase
 sta mixPulse
 sta $d422
 sta $d462
 rts

// B cycles CW6 -> previous score -> its original mix -> CW6.
// Only the two mixes of the same score share a position.
compareMix:
 lda songId
 and #$fe
 cmp #2
 bne !done+
 lda mixRows
 bne !original+
 inc mixRows
 jmp startSelection
!original:
 lda mixOriginal
 bne !default+
 inc mixOriginal
!done:
 rts
!default:
 ldx songId
 jmp selectSong

// Sweep the pulse smoothly across the longer bends. Low and
// high bytes together avoid an audible jump between coarse widths.
// Keep this phase current in both mixes for a live comparison.
mixSidRow:
 lda sidRow+4
 and #1
 beq !release+
 ldx mixPhase
 lda songId
 cmp #3
 beq !street+
 lda yardWidths,x
 bne !save+
!street:
 lda streetWidths,x
!save:
 sta mixPulse
 inx
 cpx #32
 bcc !+
 ldx #0
!:
 stx mixPhase
 jmp !profile+
!release:
 // One-frame gaps connect most street phrases. Hold the pulse there
 // and reset its phase only in a gap marked for a fresh attack.
 lda songId
 cmp #3
 bne !reset+
 lda sidRow+2
 and #$10
 beq !profile+
!reset:
 lda #0
 sta mixPhase
!profile:
 // Bit 7 is unavailable to a plain saw. The last street fill uses
 // it to carry a melody-only cutoff in bits 1..6. Decode before
 // either mix can forward this byte to the SID control register.
 lda sidRow+8
 bpl !regular+
 ldx mixOriginal
 bne !oldFill+
 and #$7e
 lsr
 sta sidRow+16
 lda #$20
 bne !storeSaw+
!oldFill:
 lda #$21
!storeSaw:
 sta sidRow+8
!regular:
 lda sidRow+2
 and #$70
 tay
 lda sidRow+2
 and #15
 sta sidRow+2
 lda mixOriginal
 beq !new+
 lda #0
 sta $d422
 sta $d462
 // The three pitched AD bytes are identical in the two original profiles.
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
 lda mixPulse
 beq !tone+
 lsr
 lsr
 lsr
 lsr
 sta sidRow+2
 lda mixPulse
 asl
 asl
 asl
 asl
 sta $d422
 sta $d462
!tone:
 // Keep the 6c courtyard response. On the street, taper the higher
 // filter openings gradually so the quick answers retain their contour.
 ldx songId
 lda sidRow+16
 cpx #3
 beq !streetFilter+
 cmp #24
 bcc !envelopes+
 sbc #4
 jmp !cutoff+
!streetFilter:
 cmp #31
 bcc !envelopes+
 cmp #58
 bcc !middle+
 sbc #58
 lsr
 clc
 adc #52
 jmp !cutoff+
!middle:
 sec
 sbc #5
!cutoff:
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
 lda mixLeadAD-2,x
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
 lda mixSawAD-2,x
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
 lda mixBassAD-2,x
!bassAD:
 sta $d42c
 sta $d46c
 rts

// Indexed by songId 2 (courtyard) or 3 (street). The street's
// saw carries whole runs rather than just the bass transient.
mixLeadAD: .byte $24,$25
mixSawAD:  .byte $04,$15
mixBassAD: .byte $16,$15

// 12-bit pulse widths in steps of 16. The normal row writer adds
// $200 on the right, matching the stereo offset in the original.
yardWidths:
 .for (var i=0; i<32; i++) {
    .byte $38 + 4*min(i,32-i)
 }
streetWidths:
 .for (var i=0; i<32; i++) {
    .byte $40 + 3*min(i,32-i)
 }
