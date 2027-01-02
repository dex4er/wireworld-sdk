// Arithmetic from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Arithmetic (
    input  wire clk,
    input  wire reset,
    output wire Sum,
    output wire Difference,
    output wire Reverse
);
    wire BitSequence_Q;
    wire BitSequence_2_Q;
    wire SerialAdder_S;
    wire BitSequence_3_Q;
    wire BitSequence_4_Q;
    wire SerialSubtractor_D;
    wire BitSequence_5_Q;
    wire BitSequence_6_Q;
    wire SerialSubtractor_2_D;

    Arithmetic_BitSequence #(.BITS(9), .START(9'b000001101)) the_BitSequence (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_Q));
    Arithmetic_BitSequence #(.BITS(9), .START(9'b000000110)) the_BitSequence_2 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_2_Q));
    Arithmetic_SerialAdder #(.START(1'b0)) the_SerialAdder (.clk(clk), .reset(reset), .tick(1'b1), .A(BitSequence_Q), .B(BitSequence_2_Q), .S(SerialAdder_S));
    Arithmetic_BitSequence #(.BITS(9), .START(9'b100001101)) the_BitSequence_3 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_3_Q));
    Arithmetic_BitSequence #(.BITS(9), .START(9'b000000110)) the_BitSequence_4 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_4_Q));
    Arithmetic_SerialSubtractor #(.START(1'b0)) the_SerialSubtractor (.clk(clk), .reset(reset), .tick(1'b1), .A(BitSequence_3_Q), .B(BitSequence_4_Q), .D(SerialSubtractor_D));
    Arithmetic_BitSequence #(.BITS(9), .START(9'b100000110)) the_BitSequence_5 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_5_Q));
    Arithmetic_BitSequence #(.BITS(9), .START(9'b000001101)) the_BitSequence_6 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_6_Q));
    Arithmetic_SerialSubtractor #(.START(1'b0)) the_SerialSubtractor_2 (.clk(clk), .reset(reset), .tick(1'b1), .A(BitSequence_5_Q), .B(BitSequence_6_Q), .D(SerialSubtractor_2_D));
    assign Sum = SerialAdder_S;
    assign Difference = SerialSubtractor_D;
    assign Reverse = SerialSubtractor_2_D;
endmodule

module Arithmetic_BitSequence #(parameter BITS = 0, START = 0) (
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

module Arithmetic_SerialAdder #(parameter START = 0) (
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

module Arithmetic_SerialSubtractor #(parameter START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire A,
    input  wire B,
    output wire D
);
    reg borrow;
    assign D = A ^ B ^ borrow;
    always @(posedge clk)
        if (reset) borrow <= START;
        else if (tick) borrow <= (A ^ B) ? B : borrow;
endmodule
