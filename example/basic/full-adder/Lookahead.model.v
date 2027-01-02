// Lookahead from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 5 generations in WireWorld. After a tick with reset all is as at the start.

module Lookahead (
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
    wire LookAhead_P0;
    wire LookAhead_G0;
    wire LookAhead_P1;
    wire LookAhead_P;
    wire LookAhead_G;
    wire PairSums_S0;
    wire PairSums_S1;
    wire PairSums_Carry;
    wire Alarm_2_Y;
    wire Alarm_3_Y;
    wire Alarm_4_Y;
    wire Alarm_5_Y;
    wire Alarm_6_Y;
    wire Alarm_7_Y;
    wire LookAhead_2_P0;
    wire LookAhead_2_G0;
    wire LookAhead_2_P1;
    wire LookAhead_2_P;
    wire LookAhead_2_G;
    wire PairSums_2_S0;
    wire PairSums_2_S1;
    wire PairSums_2_Carry;
    wire Alarm_8_Y;
    wire Alarm_9_Y;
    wire Alarm_10_Y;
    wire Alarm_11_Y;
    wire Alarm_12_Y;
    wire Alarm_13_Y;
    wire Alarm_14_Y;

    Lookahead_Alarm #(.START(1'b0)) the_Alarm (.clk(clk), .reset(reset), .tick(1'b1), .A(CarryIn), .Y(Alarm_Y), .light(light_Alarm));
    Lookahead_LookAhead the_LookAhead (.A0(Alarm_2_Y), .B0(Alarm_3_Y), .A1(Alarm_4_Y), .B1(Alarm_5_Y), .P0(LookAhead_P0), .G0(LookAhead_G0), .P1(LookAhead_P1), .P(LookAhead_P), .G(LookAhead_G));
    Lookahead_PairSums the_PairSums (.CarryIn(Alarm_Y), .P0(LookAhead_P0), .G0(LookAhead_G0), .P1(LookAhead_P1), .P(LookAhead_P), .G(LookAhead_G), .S0(PairSums_S0), .S1(PairSums_S1), .Carry(PairSums_Carry));
    Lookahead_Alarm #(.START(1'b0)) the_Alarm_2 (.clk(clk), .reset(reset), .tick(1'b1), .A(A0), .Y(Alarm_2_Y), .light(light_Alarm_2));
    Lookahead_Alarm #(.START(1'b0)) the_Alarm_3 (.clk(clk), .reset(reset), .tick(1'b1), .A(B0), .Y(Alarm_3_Y), .light(light_Alarm_3));
    Lookahead_Alarm #(.START(1'b0)) the_Alarm_4 (.clk(clk), .reset(reset), .tick(1'b1), .A(A1), .Y(Alarm_4_Y), .light(light_Alarm_4));
    Lookahead_Alarm #(.START(1'b0)) the_Alarm_5 (.clk(clk), .reset(reset), .tick(1'b1), .A(B1), .Y(Alarm_5_Y), .light(light_Alarm_5));
    Lookahead_Alarm #(.START(1'b0)) the_Alarm_6 (.clk(clk), .reset(reset), .tick(1'b1), .A(PairSums_S0), .Y(Alarm_6_Y), .light(light_Alarm_6));
    Lookahead_Alarm #(.START(1'b0)) the_Alarm_7 (.clk(clk), .reset(reset), .tick(1'b1), .A(PairSums_S1), .Y(Alarm_7_Y), .light(light_Alarm_7));
    Lookahead_LookAhead the_LookAhead_2 (.A0(Alarm_8_Y), .B0(Alarm_9_Y), .A1(Alarm_10_Y), .B1(Alarm_11_Y), .P0(LookAhead_2_P0), .G0(LookAhead_2_G0), .P1(LookAhead_2_P1), .P(LookAhead_2_P), .G(LookAhead_2_G));
    Lookahead_PairSums the_PairSums_2 (.CarryIn(PairSums_Carry), .P0(LookAhead_2_P0), .G0(LookAhead_2_G0), .P1(LookAhead_2_P1), .P(LookAhead_2_P), .G(LookAhead_2_G), .S0(PairSums_2_S0), .S1(PairSums_2_S1), .Carry(PairSums_2_Carry));
    Lookahead_Alarm #(.START(1'b0)) the_Alarm_8 (.clk(clk), .reset(reset), .tick(1'b1), .A(A2), .Y(Alarm_8_Y), .light(light_Alarm_8));
    Lookahead_Alarm #(.START(1'b0)) the_Alarm_9 (.clk(clk), .reset(reset), .tick(1'b1), .A(B2), .Y(Alarm_9_Y), .light(light_Alarm_9));
    Lookahead_Alarm #(.START(1'b0)) the_Alarm_10 (.clk(clk), .reset(reset), .tick(1'b1), .A(A3), .Y(Alarm_10_Y), .light(light_Alarm_10));
    Lookahead_Alarm #(.START(1'b0)) the_Alarm_11 (.clk(clk), .reset(reset), .tick(1'b1), .A(B3), .Y(Alarm_11_Y), .light(light_Alarm_11));
    Lookahead_Alarm #(.START(1'b0)) the_Alarm_12 (.clk(clk), .reset(reset), .tick(1'b1), .A(PairSums_2_S0), .Y(Alarm_12_Y), .light(light_Alarm_12));
    Lookahead_Alarm #(.START(1'b0)) the_Alarm_13 (.clk(clk), .reset(reset), .tick(1'b1), .A(PairSums_2_S1), .Y(Alarm_13_Y), .light(light_Alarm_13));
    Lookahead_Alarm #(.START(1'b0)) the_Alarm_14 (.clk(clk), .reset(reset), .tick(1'b1), .A(PairSums_2_Carry), .Y(Alarm_14_Y), .light(light_Alarm_14));
    assign S0 = Alarm_6_Y;
    assign S1 = Alarm_7_Y;
    assign S2 = Alarm_12_Y;
    assign S3 = Alarm_13_Y;
    assign Carry = Alarm_14_Y;
endmodule

module Lookahead_Alarm #(parameter START = 0) (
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

module Lookahead_LookAhead (
    input  wire A0,
    input  wire B0,
    input  wire A1,
    input  wire B1,
    output wire P0,
    output wire G0,
    output wire P1,
    output wire P,
    output wire G
);
    wire [15:0] P0_for = 16'b0110011001100110;
    assign P0 = P0_for[{B1, A1, B0, A0}];
    wire [15:0] G0_for = 16'b1000100010001000;
    assign G0 = G0_for[{B1, A1, B0, A0}];
    wire [15:0] P1_for = 16'b0000111111110000;
    assign P1 = P1_for[{B1, A1, B0, A0}];
    wire [15:0] P_for = 16'b0000011001100000;
    assign P = P_for[{B1, A1, B0, A0}];
    wire [15:0] G_for = 16'b1111100010000000;
    assign G = G_for[{B1, A1, B0, A0}];
endmodule

module Lookahead_PairSums (
    input  wire CarryIn,
    input  wire P0,
    input  wire G0,
    input  wire P1,
    input  wire P,
    input  wire G,
    output wire S0,
    output wire S1,
    output wire Carry
);
    wire [63:0] S0_for = 64'b0110011001100110011001100110011001100110011001100110011001100110;
    assign S0 = S0_for[{G, P, P1, G0, P0, CarryIn}];
    wire [63:0] S1_for = 64'b0000011111111000000001111111100000000111111110000000011111111000;
    assign S1 = S1_for[{G, P, P1, G0, P0, CarryIn}];
    wire [63:0] Carry_for = 64'b1111111111111111111111111111111110101010101010100000000000000000;
    assign Carry = Carry_for[{G, P, P1, G0, P0, CarryIn}];
endmodule
