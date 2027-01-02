// Accumulator from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Accumulator (
    input  wire clk,
    input  wire reset,
    output wire Q
);
    wire Memory_Q;
    wire Memory_Tap;
    wire BitSequence_Q;
    wire BitSequence_2_Q;
    wire SerialAdder_S;
    wire SerialAdder_B_late;

    Accumulator_Memory #(.BITS(16), .START(16'b0000000000000000)) the_Memory (.clk(clk), .reset(reset), .tick(1'b1), .D(SerialAdder_S), .W(BitSequence_2_Q), .Q(Memory_Q), .Tap(Memory_Tap));
    Accumulator_BitSequence #(.BITS(16), .START(16'b0000000000000011)) the_BitSequence (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_Q));
    Accumulator_BitSequence #(.BITS(16), .START(16'b0000000000001111)) the_BitSequence_2 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_2_Q));
    Accumulator_late #(.LATE(10), .BITS(10), .START(10'b0000000000)) SerialAdder_B_late_wire (.clk(clk), .reset(reset), .A(Memory_Tap), .Y(SerialAdder_B_late));
    Accumulator_SerialAdder #(.START(1'b0)) the_SerialAdder (.clk(clk), .reset(reset), .tick(1'b1), .A(BitSequence_Q), .B(SerialAdder_B_late), .S(SerialAdder_S));
    assign Q = Memory_Q;
endmodule

module Accumulator_Memory #(parameter BITS = 0, START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire D,
    input  wire W,
    output wire Q,
    output wire Tap
);
    reg [BITS-1:0] kept;
    assign Q = kept[0];
    assign Tap = kept[10];
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= {(W ? D : kept[0]), kept} >> 1;
endmodule

module Accumulator_BitSequence #(parameter BITS = 0, START = 0) (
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

module Accumulator_late #(parameter LATE = 0, BITS = 0, START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire A,
    output wire Y
);
    reg [BITS-1:0] kept;
    wire [BITS:0] on_the_way = {1'b0, kept} | ({{BITS{1'b0}}, A} << LATE);
    assign Y = on_the_way[0];

    always @(posedge clk)
        if (reset) kept <= START;
        else kept <= on_the_way[BITS:1];
endmodule

module Accumulator_SerialAdder #(parameter START = 0) (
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
