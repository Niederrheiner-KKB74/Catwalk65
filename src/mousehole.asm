// Stage 4d11. The last rat in each quarter retreats at the right
// turn of its patrol. Negative X pages are invisible and non-contact.
// $ff remains the permanent swat marker. Spawn restores all X pages.
.const HOLE_WAIT = 24             // patrol advances at 20 Hz
.if (HOLE_WAIT > 126) { .error "Mouse hole timer overlaps removed rat" }

// Called for rats only. Preserve X, carry skips this patrol step.
inMousehole:
 lda ratHi,x
 bmi !hidden+
 lda trailBank
 bne !walk+
 txa
 and #7
 cmp #7
 bne !walk+
 lda rats,x
 cmp maxX,x
 bne !walk+
 lda #($80+HOLE_WAIT)
 sta ratHi,x
 sec
 rts
!hidden:
 cmp #$ff
 beq !wait+
 cmp #$80
 beq !door+
 dec ratHi,x
!wait:
 sec
 rts
!door:
 // Never emerge within striking distance of Ami on the pavement.
 // Recheck the full world position even when she crosses a page.
 lda feet+1
 cmp #>GROUND
 bne !out+
 lda feet
 cmp #<(GROUND-32)
 bcc !out+
 sec
 lda worldX
 sbc maxX,x
 tay
 lda worldX+1
 sbc maxXHi,x
 pha
 tya
 clc
 adc #40
 tay
 pla
 adc #0
 bne !out+
 cpy #81
 bcc !wait-
!out:
 // Already turned left. Walk two pixels now to clear the entrance.
 lda maxXHi,x
 sta ratHi,x
!walk:
 clc
 rts
