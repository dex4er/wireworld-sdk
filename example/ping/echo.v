// The circuit of echo.py for real electronics: the reply to a ping, while its bits go by.
//
// A bit of the message comes on A with each tick of clk, the lowest one of each byte first, and Start is 1 together with the first
// one. The reply leaves on Y 16 ticks later. Both circuits give the same bits at the same time.
//
// In WireWorld four long wires tell when something has to happen, as a signal needs time to get through them. Here a wire takes no
// time, and a flip-flop for each tick would be expensive, so a counter of 6 bits does it.

module echo (
    input  wire clk,
    input  wire A,
    input  wire Start,
    output wire Y
);

    // The last 16 bits of the message.
    reg [15:0] kept;
    // The place of the bit that is on A. It stops at 48, as nothing changes behind the checksum. When the power comes on it may be anywhere,
    // but then it gets there by itself.
    reg [5:0] place;
    reg carry;

    wire late = kept[0];
    // From 32 to 47 the checksum leaves. It goes through the adder for the second time then, now with the carry of the first one.
    wire second = place[5] & ~place[4];
    // At 19 and at 35, the bit 3 in both rounds.
    wire eight = (place[3:0] == 4'd3) & (place[5] ^ place[4]);
    wire bit_in = second ? late : A;

    // At 19 the bit 3 of the type leaves, and it has to be 0 in a reply.
    assign Y = second ? bit_in ^ eight ^ carry : late & ~eight;

    always @(posedge clk) begin
        kept  <= {A, kept[15:1]};
        // Nothing clears it before a message: the code is 0, and a pair of zeros leaves no carry.
        carry <= (bit_in & eight) | (bit_in & carry) | (eight & carry);
        if (Start)
            place <= 6'd1;
        else if (~(place[5] & place[4]))
            place <= place + 6'd1;
    end

endmodule
