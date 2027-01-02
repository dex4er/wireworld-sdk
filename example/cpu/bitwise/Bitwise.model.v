// Bitwise from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Bitwise (
    input  wire clk,
    input  wire reset,
    output wire And,
    output wire Nand,
    output wire Or,
    output wire Nor,
    output wire Xor,
    output wire Xnor,
    output wire Imply,
    output wire Nimply,
    output wire Not
);
    wire And_Y;
    wire BitSequence_Q;
    wire BitSequence_2_Q;
    wire Nand_Y;
    wire BitSequence_3_Q;
    wire BitSequence_4_Q;
    wire Or_Y;
    wire BitSequence_5_Q;
    wire BitSequence_6_Q;
    wire Nor_Y;
    wire BitSequence_7_Q;
    wire BitSequence_8_Q;
    wire Xor_Y;
    wire BitSequence_9_Q;
    wire BitSequence_10_Q;
    wire Xnor_Y;
    wire BitSequence_11_Q;
    wire BitSequence_12_Q;
    wire Imply_Y;
    wire BitSequence_13_Q;
    wire BitSequence_14_Q;
    wire Nimply_Y;
    wire BitSequence_15_Q;
    wire BitSequence_16_Q;
    wire Not_Y;
    wire BitSequence_17_Q;

    Bitwise_And the_And (.A(BitSequence_Q), .B(BitSequence_2_Q), .Y(And_Y));
    Bitwise_BitSequence #(.BITS(8), .START(8'b00001111)) the_BitSequence (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_Q));
    Bitwise_BitSequence #(.BITS(8), .START(8'b00110011)) the_BitSequence_2 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_2_Q));
    Bitwise_Nand the_Nand (.A(BitSequence_3_Q), .B(BitSequence_4_Q), .Y(Nand_Y));
    Bitwise_BitSequence #(.BITS(8), .START(8'b00001111)) the_BitSequence_3 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_3_Q));
    Bitwise_BitSequence #(.BITS(8), .START(8'b00110011)) the_BitSequence_4 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_4_Q));
    Bitwise_Or the_Or (.A(BitSequence_5_Q), .B(BitSequence_6_Q), .Y(Or_Y));
    Bitwise_BitSequence #(.BITS(8), .START(8'b00001111)) the_BitSequence_5 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_5_Q));
    Bitwise_BitSequence #(.BITS(8), .START(8'b00110011)) the_BitSequence_6 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_6_Q));
    Bitwise_Nor the_Nor (.A(BitSequence_7_Q), .B(BitSequence_8_Q), .Y(Nor_Y));
    Bitwise_BitSequence #(.BITS(8), .START(8'b00001111)) the_BitSequence_7 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_7_Q));
    Bitwise_BitSequence #(.BITS(8), .START(8'b00110011)) the_BitSequence_8 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_8_Q));
    Bitwise_Xor the_Xor (.A(BitSequence_9_Q), .B(BitSequence_10_Q), .Y(Xor_Y));
    Bitwise_BitSequence #(.BITS(8), .START(8'b00001111)) the_BitSequence_9 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_9_Q));
    Bitwise_BitSequence #(.BITS(8), .START(8'b00110011)) the_BitSequence_10 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_10_Q));
    Bitwise_Xnor the_Xnor (.A(BitSequence_11_Q), .B(BitSequence_12_Q), .Y(Xnor_Y));
    Bitwise_BitSequence #(.BITS(8), .START(8'b00001111)) the_BitSequence_11 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_11_Q));
    Bitwise_BitSequence #(.BITS(8), .START(8'b00110011)) the_BitSequence_12 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_12_Q));
    Bitwise_Imply the_Imply (.A(BitSequence_13_Q), .B(BitSequence_14_Q), .Y(Imply_Y));
    Bitwise_BitSequence #(.BITS(8), .START(8'b00001111)) the_BitSequence_13 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_13_Q));
    Bitwise_BitSequence #(.BITS(8), .START(8'b00110011)) the_BitSequence_14 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_14_Q));
    Bitwise_Nimply the_Nimply (.A(BitSequence_15_Q), .B(BitSequence_16_Q), .Y(Nimply_Y));
    Bitwise_BitSequence #(.BITS(8), .START(8'b00001111)) the_BitSequence_15 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_15_Q));
    Bitwise_BitSequence #(.BITS(8), .START(8'b00110011)) the_BitSequence_16 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_16_Q));
    Bitwise_Not the_Not (.A(BitSequence_17_Q), .Y(Not_Y));
    Bitwise_BitSequence #(.BITS(8), .START(8'b00001111)) the_BitSequence_17 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_17_Q));
    assign And = And_Y;
    assign Nand = Nand_Y;
    assign Or = Or_Y;
    assign Nor = Nor_Y;
    assign Xor = Xor_Y;
    assign Xnor = Xnor_Y;
    assign Imply = Imply_Y;
    assign Nimply = Nimply_Y;
    assign Not = Not_Y;
endmodule

module Bitwise_And (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & B;
endmodule

module Bitwise_BitSequence #(parameter BITS = 0, START = 0) (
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

module Bitwise_Nand (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = ~(A & B);
endmodule

module Bitwise_Or (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A | B;
endmodule

module Bitwise_Nor (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = ~(A | B);
endmodule

module Bitwise_Xor (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A ^ B;
endmodule

module Bitwise_Xnor (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = ~(A ^ B);
endmodule

module Bitwise_Imply (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = ~A | B;
endmodule

module Bitwise_Nimply (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & ~B;
endmodule

module Bitwise_Not (
    input  wire A,
    output wire Y
);
    assign Y = ~A;
endmodule
