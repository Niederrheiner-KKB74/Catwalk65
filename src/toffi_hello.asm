// Stage 8c. Two unused alley counters, cleared together at spawn.
// Start the greeting only on an undisturbed first half second. Toffi
// can finish his own jump while Ami is already moving away.
.label helloTicks = alleyTime+2
.label ventTicks = alleyTime+3
.const HELLO_FIRST = 20
.const HELLO_END = 80
.const VENT_LAST = 32
.if (ventTicks+1 != cartonFrame) { .error "Guide clocks outside spawn reset" }
stepFriend:
 lda helloTicks
 cmp #HELLO_END
 bcs !vent+
 cmp #HELLO_FIRST
 bcs !playing+
 lda worldX
 ora worldX+1
 ora keys
 ora edge
 beq !playing+
 lda #HELLO_END
 sta helloTicks
 bne !normal+
!playing:
 inc helloTicks
 // Let the first approach latch even when Ami runs past the table.
 // Toffi starts the demonstration only after his paws are back on it.
 lda guideTime
 bne !done+
 beq !normal+
!vent:
 lda ventTicks
 cmp #VENT_LAST
 bcs !normal+
 cmp #0
 bne !advance+
 lda worldX+1
 cmp #3
 bne !normal+
 lda worldX
 cmp #<1006
 bcc !normal+
!advance:
 inc ventTicks
!normal:
 jmp stepGuide
!done:
 rts

// The two extra clips share the alley record format. A starting high
// byte of 1 in the shift pair adds 1024 before indexing with 5*Y.
// The first record at index 20 starts four bytes after the two alleys.
friendFrame:
 ldy helloTicks
 cpy #HELLO_FIRST
 bcc !ordinary+
 cpy #HELLO_END
 bcc !play+
 lda worldX+1
 cmp #3
 bcc !ordinary+
 cmp #6
 bcs !ordinary+
 // Give a wall demonstration priority if Ami has not finished it.
 lda alleyTime
 beq !sniff+
 cmp #96
 bcc !ordinary+
!sniff:
 lda ventTicks
 bne !leap+
 lda timer
 lsr
 lsr
 and #15
 ora #80
 bne !index+
!leap:
 clc
 adc #95
!index:
 tay
!play:
 ldx #2
 lda #1
 jmp guideRecord
!ordinary:
 jmp alleyFrame
