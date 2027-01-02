// Adder from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 5 generations in WireWorld. After a tick with reset all is as at the start.

module Adder (
    input  wire clk,
    input  wire reset,
    input  wire CarryIn,
    input  wire A0,
    input  wire B0,
    input  wire A1,
    input  wire B1,
    input  wire A2,
    input  wire B2,
    input  wire A3,
    input  wire B3,
    output wire S0,
    output wire S1,
    output wire S2,
    output wire S3,
    output wire Carry,
    output wire light_Alarm,
    output wire light_Alarm_2,
    output wire light_Alarm_3,
    output wire light_Alarm_4,
    output wire light_Alarm_5,
    output wire light_Alarm_6,
    output wire light_Alarm_7,
    output wire light_Alarm_8,
    output wire light_Alarm_9,
    output wire light_Alarm_10,
    output wire light_Alarm_11,
    output wire light_Alarm_12,
    output wire light_Alarm_13,
    output wire light_Alarm_14
);
    wire Alarm_Y;
    wire FullAdder_Sum;
    wire FullAdder_Carry;
    wire Alarm_2_Y;
    wire Alarm_3_Y;
    wire Alarm_4_Y;
    wire FullAdder_2_Sum;
    wire FullAdder_2_Carry;
    wire Alarm_5_Y;
    wire Alarm_6_Y;
    wire Alarm_7_Y;
    wire FullAdder_3_Sum;
    wire FullAdder_3_Carry;
    wire Alarm_8_Y;
    wire Alarm_9_Y;
    wire Alarm_10_Y;
    wire FullAdder_4_Sum;
    wire FullAdder_4_Carry;
    wire Alarm_11_Y;
    wire Alarm_12_Y;
    wire Alarm_13_Y;
    wire Alarm_14_Y;

    Adder_Alarm #(.START(1'b0)) the_Alarm (.clk(clk), .reset(reset), .tick(1'b1), .A(CarryIn), .Y(Alarm_Y), .light(light_Alarm));
    Adder_FullAdder the_FullAdder (.A(Alarm_2_Y), .B(Alarm_3_Y), .CarryIn(Alarm_Y), .Sum(FullAdder_Sum), .Carry(FullAdder_Carry));
    Adder_Alarm #(.START(1'b0)) the_Alarm_2 (.clk(clk), .reset(reset), .tick(1'b1), .A(A0), .Y(Alarm_2_Y), .light(light_Alarm_2));
    Adder_Alarm #(.START(1'b0)) the_Alarm_3 (.clk(clk), .reset(reset), .tick(1'b1), .A(B0), .Y(Alarm_3_Y), .light(light_Alarm_3));
    Adder_Alarm #(.START(1'b0)) the_Alarm_4 (.clk(clk), .reset(reset), .tick(1'b1), .A(FullAdder_Sum), .Y(Alarm_4_Y), .light(light_Alarm_4));
    Adder_FullAdder the_FullAdder_2 (.A(Alarm_5_Y), .B(Alarm_6_Y), .CarryIn(FullAdder_Carry), .Sum(FullAdder_2_Sum), .Carry(FullAdder_2_Carry));
    Adder_Alarm #(.START(1'b0)) the_Alarm_5 (.clk(clk), .reset(reset), .tick(1'b1), .A(A1), .Y(Alarm_5_Y), .light(light_Alarm_5));
    Adder_Alarm #(.START(1'b0)) the_Alarm_6 (.clk(clk), .reset(reset), .tick(1'b1), .A(B1), .Y(Alarm_6_Y), .light(light_Alarm_6));
    Adder_Alarm #(.START(1'b0)) the_Alarm_7 (.clk(clk), .reset(reset), .tick(1'b1), .A(FullAdder_2_Sum), .Y(Alarm_7_Y), .light(light_Alarm_7));
    Adder_FullAdder the_FullAdder_3 (.A(Alarm_8_Y), .B(Alarm_9_Y), .CarryIn(FullAdder_2_Carry), .Sum(FullAdder_3_Sum), .Carry(FullAdder_3_Carry));
    Adder_Alarm #(.START(1'b0)) the_Alarm_8 (.clk(clk), .reset(reset), .tick(1'b1), .A(A2), .Y(Alarm_8_Y), .light(light_Alarm_8));
    Adder_Alarm #(.START(1'b0)) the_Alarm_9 (.clk(clk), .reset(reset), .tick(1'b1), .A(B2), .Y(Alarm_9_Y), .light(light_Alarm_9));
    Adder_Alarm #(.START(1'b0)) the_Alarm_10 (.clk(clk), .reset(reset), .tick(1'b1), .A(FullAdder_3_Sum), .Y(Alarm_10_Y), .light(light_Alarm_10));
    Adder_FullAdder the_FullAdder_4 (.A(Alarm_11_Y), .B(Alarm_12_Y), .CarryIn(FullAdder_3_Carry), .Sum(FullAdder_4_Sum), .Carry(FullAdder_4_Carry));
    Adder_Alarm #(.START(1'b0)) the_Alarm_11 (.clk(clk), .reset(reset), .tick(1'b1), .A(A3), .Y(Alarm_11_Y), .light(light_Alarm_11));
    Adder_Alarm #(.START(1'b0)) the_Alarm_12 (.clk(clk), .reset(reset), .tick(1'b1), .A(B3), .Y(Alarm_12_Y), .light(light_Alarm_12));
    Adder_Alarm #(.START(1'b0)) the_Alarm_13 (.clk(clk), .reset(reset), .tick(1'b1), .A(FullAdder_4_Sum), .Y(Alarm_13_Y), .light(light_Alarm_13));
    Adder_Alarm #(.START(1'b0)) the_Alarm_14 (.clk(clk), .reset(reset), .tick(1'b1), .A(FullAdder_4_Carry), .Y(Alarm_14_Y), .light(light_Alarm_14));
    assign S0 = Alarm_4_Y;
    assign S1 = Alarm_7_Y;
    assign S2 = Alarm_10_Y;
    assign S3 = Alarm_13_Y;
    assign Carry = Alarm_14_Y;
endmodule

module Adder_Alarm #(parameter START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire A,
    output wire Y,
    output wire light
);
    reg kept;
    assign Y = A;
    assign light = kept | A;
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= light;
endmodule

module Adder_FullAdder (
    input  wire A,
    input  wire B,
    input  wire CarryIn,
    output wire Sum,
    output wire Carry
);
    wire [7:0] Sum_for = 8'b10010110;
    assign Sum = Sum_for[{CarryIn, B, A}];
    wire [7:0] Carry_for = 8'b11101000;
    assign Carry = Carry_for[{CarryIn, B, A}];
endmodule
