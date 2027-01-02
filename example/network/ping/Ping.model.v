// Ping from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Ping (
    input  wire clk,
    input  wire reset,
    output wire Reply
);
    wire BitSequence_Q;
    wire Clock_Y;
    wire Echo_Shift_Y;
    wire Echo_Shift_2_Y;
    wire Echo_Shift_3_Y;
    wire Echo_Shift_4_Y;
    wire Echo_FlipFlopRS_Q;
    wire Echo_Shift_5_Y;
    wire Echo_Multiplexer_Y;
    wire Echo_Or_Y;
    wire Echo_SerialAdder_S;
    wire Echo_Multiplexer_2_Y;
    wire Echo_Nimply_Y;

    Ping_BitSequence #(.BITS(72), .START(72'b000000000000000100000000001101000001001011001010111001010000000000001000)) the_BitSequence (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_Q));
    Ping_Clock #(.BITS(72), .START(72'b000000000000000000000000000000000000000000000000000000000000000000000001)) the_Clock (.clk(clk), .reset(reset), .tick(1'b1), .Y(Clock_Y));
    Ping_Shift #(.BITS(19), .START(19'b0000000000000000000)) the_Echo_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(Clock_Y), .Y(Echo_Shift_Y));
    Ping_Shift #(.BITS(13), .START(13'b0000000000000)) the_Echo_Shift_2 (.clk(clk), .reset(reset), .tick(1'b1), .A(Echo_Shift_Y), .Y(Echo_Shift_2_Y));
    Ping_Shift #(.BITS(3), .START(3'b000)) the_Echo_Shift_3 (.clk(clk), .reset(reset), .tick(1'b1), .A(Echo_Shift_2_Y), .Y(Echo_Shift_3_Y));
    Ping_Shift #(.BITS(13), .START(13'b0000000000000)) the_Echo_Shift_4 (.clk(clk), .reset(reset), .tick(1'b1), .A(Echo_Shift_3_Y), .Y(Echo_Shift_4_Y));
    Ping_FlipFlopRS #(.START(1'b0)) the_Echo_FlipFlopRS (.clk(clk), .reset(reset), .tick(1'b1), .S(Echo_Shift_2_Y), .R(Echo_Shift_4_Y), .Q(Echo_FlipFlopRS_Q));
    Ping_Shift #(.BITS(16), .START(16'b0000000000000000)) the_Echo_Shift_5 (.clk(clk), .reset(reset), .tick(1'b1), .A(BitSequence_Q), .Y(Echo_Shift_5_Y));
    Ping_Multiplexer the_Echo_Multiplexer (.A(BitSequence_Q), .B(Echo_Shift_5_Y), .S(Echo_FlipFlopRS_Q), .Y(Echo_Multiplexer_Y));
    Ping_Or the_Echo_Or (.A(Echo_Shift_Y), .B(Echo_Shift_3_Y), .Y(Echo_Or_Y));
    Ping_SerialAdder #(.START(1'b0)) the_Echo_SerialAdder (.clk(clk), .reset(reset), .tick(1'b1), .A(Echo_Multiplexer_Y), .B(Echo_Or_Y), .S(Echo_SerialAdder_S));
    Ping_Multiplexer the_Echo_Multiplexer_2 (.A(Echo_Shift_5_Y), .B(Echo_SerialAdder_S), .S(Echo_FlipFlopRS_Q), .Y(Echo_Multiplexer_2_Y));
    Ping_Nimply the_Echo_Nimply (.A(Echo_Multiplexer_2_Y), .B(Echo_Shift_Y), .Y(Echo_Nimply_Y));
    assign Reply = Echo_Nimply_Y;
endmodule

module Ping_BitSequence #(parameter BITS = 0, START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    output wire Q
);
    reg [BITS-1:0] kept;
    assign Q = kept[0];
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= {kept[0], kept} >> 1;
endmodule

module Ping_Clock #(parameter BITS = 0, START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    output wire Y
);
    reg [BITS-1:0] kept;
    assign Y = kept[0];
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= {kept[0], kept} >> 1;
endmodule

module Ping_Shift #(parameter BITS = 0, START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire A,
    output wire Y
);
    reg [BITS-1:0] kept;
    assign Y = kept[0];
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= {A, kept} >> 1;
endmodule

module Ping_FlipFlopRS #(parameter START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire S,
    input  wire R,
    output wire Q
);
    reg kept;
    assign Q = (kept | S) & ~R;
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= Q;
endmodule

module Ping_Multiplexer (
    input  wire A,
    input  wire B,
    input  wire S,
    output wire Y
);
    assign Y = S ? B : A;
endmodule

module Ping_Or (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A | B;
endmodule

module Ping_SerialAdder #(parameter START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire A,
    input  wire B,
    output wire S
);
    reg carry;
    assign S = A ^ B ^ carry;
    always @(posedge clk)
        if (reset) carry <= START;
        else if (tick) carry <= (A & B) | (carry & (A | B));
endmodule

module Ping_Nimply (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & ~B;
endmodule
