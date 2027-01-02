// Mov from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Mov (
    input  wire clk,
    input  wire reset,
    output wire Q3,
    output wire Q2,
    output wire Q1,
    output wire Q0,
    output wire light_A0,
    output wire light_A1,
    output wire light_A2,
    output wire light_A3,
    output wire light_B0,
    output wire light_B1,
    output wire light_B2,
    output wire light_B3
);
    wire BitSequence_Q;
    wire BitSequence_2_Q;
    wire BitSequence_3_Q;
    wire BitSequence_4_Q;
    wire BitSequence_5_Q;
    wire BitSequence_6_Q;
    wire Register_Q0;
    wire Register_Q1;
    wire Register_Q2;
    wire Register_Q3;
    wire Register_2_Q0;
    wire Register_2_Q1;
    wire Register_2_Q2;
    wire Register_2_Q3;
    wire A3_Y;
    wire A2_Y;
    wire A1_Y;
    wire A0_Y;
    wire B3_Y;
    wire B2_Y;
    wire B1_Y;
    wire B0_Y;

    Mov_BitSequence #(.BITS(128), .START(128'b00000000000000000000000000000001000000000000000000000000000000010000000000000000000000000000000000000000000000010000000000000000)) the_BitSequence (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_Q));
    Mov_BitSequence #(.BITS(128), .START(128'b01000000000000000000000000000000010000000000000000000000000000000100000000000000010000000000000000000000000000000100000000000000)) the_BitSequence_2 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_2_Q));
    Mov_BitSequence #(.BITS(128), .START(128'b00000000000000000000000000000000010000000000000000000000000000000000000000000000010000000000000000000000000000000000000000000000)) the_BitSequence_3 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_3_Q));
    Mov_BitSequence #(.BITS(128), .START(128'b00000000000000000000000000000000000000000000000000000000000000000000000000000000010000000000000000000000000000000100000000000000)) the_BitSequence_4 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_4_Q));
    Mov_BitSequence #(.BITS(128), .START(128'b00000000000000000000000000000000010000000000000000000000000000000100000000000000000000000000000000000000000000000000000000000000)) the_BitSequence_5 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_5_Q));
    Mov_BitSequence #(.BITS(128), .START(128'b00000000000000000000000000000000000000000000000000000000000000000100000000000000000000000000000000000000000000000100000000000000)) the_BitSequence_6 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_6_Q));
    Mov_Register #(.START(4'b0000)) the_Register (.clk(clk), .reset(reset), .tick(1'b1), .W(BitSequence_2_Q), .D0(BitSequence_6_Q), .D1(BitSequence_5_Q), .D2(BitSequence_4_Q), .D3(BitSequence_3_Q), .Q0(Register_Q0), .Q1(Register_Q1), .Q2(Register_Q2), .Q3(Register_Q3));
    Mov_Register #(.START(4'b0000)) the_Register_2 (.clk(clk), .reset(reset), .tick(1'b1), .W(BitSequence_Q), .D0(A0_Y), .D1(A1_Y), .D2(A2_Y), .D3(A3_Y), .Q0(Register_2_Q0), .Q1(Register_2_Q1), .Q2(Register_2_Q2), .Q3(Register_2_Q3));
    Mov_Lamp the_A3 (.A(Register_Q3), .Y(A3_Y), .light(light_A3));
    Mov_Lamp the_A2 (.A(Register_Q2), .Y(A2_Y), .light(light_A2));
    Mov_Lamp the_A1 (.A(Register_Q1), .Y(A1_Y), .light(light_A1));
    Mov_Lamp the_A0 (.A(Register_Q0), .Y(A0_Y), .light(light_A0));
    Mov_Lamp the_B3 (.A(Register_2_Q3), .Y(B3_Y), .light(light_B3));
    Mov_Lamp the_B2 (.A(Register_2_Q2), .Y(B2_Y), .light(light_B2));
    Mov_Lamp the_B1 (.A(Register_2_Q1), .Y(B1_Y), .light(light_B1));
    Mov_Lamp the_B0 (.A(Register_2_Q0), .Y(B0_Y), .light(light_B0));
    assign Q3 = B3_Y;
    assign Q2 = B2_Y;
    assign Q1 = B1_Y;
    assign Q0 = B0_Y;
endmodule

module Mov_BitSequence #(parameter BITS = 0, START = 0) (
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

module Mov_Register #(parameter START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire W,
    input  wire D0,
    input  wire D1,
    input  wire D2,
    input  wire D3,
    output wire Q0,
    output wire Q1,
    output wire Q2,
    output wire Q3
);
    reg [3:0] kept;
    assign {Q3, Q2, Q1, Q0} = kept;
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= W ? {D3, D2, D1, D0} : kept;
endmodule

module Mov_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule
