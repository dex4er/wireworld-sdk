// Add from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Add (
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
    wire Clock_Y;
    wire BitSequence_Q;
    wire BitSequence_2_Q;
    wire BitSequence_3_Q;
    wire BitSequence_4_Q;
    wire BitSequence_5_Q;
    wire BitSequence_6_Q;
    wire BitSequence_7_Q;
    wire And_Y;
    wire And_2_Y;
    wire And_3_Y;
    wire Register_Q0;
    wire Register_Q1;
    wire Register_Q2;
    wire Register_Q3;
    wire Adder_S0;
    wire Adder_S1;
    wire Adder_S2;
    wire Adder_S3;
    wire Adder_Carry;
    wire Register_2_Q0;
    wire Register_2_Q1;
    wire Register_2_Q2;
    wire Register_2_Q3;
    wire And_4_Y;
    wire CrossAnd_Y;
    wire CrossAnd_2_Y;
    wire And_5_Y;
    wire A3_Y;
    wire A2_Y;
    wire A1_Y;
    wire A0_Y;
    wire B3_Y;
    wire B2_Y;
    wire B1_Y;
    wire B0_Y;
    wire And_4_B_late;
    wire Cross_5_B_late;
    wire Cross_6_A_late;
    wire And_5_B_late;
    wire Cross_5_A_late;
    wire Cross_6_B_late;

    Add_Clock #(.BITS(81), .START(81'b000000000000000000000000000000000000000000000000000000000000000000000000000000001)) the_Clock (.clk(clk), .reset(reset), .tick(1'b1), .Y(Clock_Y));
    Add_BitSequence #(.BITS(8), .START(8'b11011010)) the_BitSequence (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_Q));
    Add_BitSequence #(.BITS(8), .START(8'b00100101)) the_BitSequence_2 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_2_Q));
    Add_BitSequence #(.BITS(8), .START(8'b11011000)) the_BitSequence_3 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_3_Q));
    Add_BitSequence #(.BITS(8), .START(8'b00000000)) the_BitSequence_4 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_4_Q));
    Add_BitSequence #(.BITS(8), .START(8'b00100001)) the_BitSequence_5 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_5_Q));
    Add_BitSequence #(.BITS(8), .START(8'b00100100)) the_BitSequence_6 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_6_Q));
    Add_BitSequence #(.BITS(8), .START(8'b00000101)) the_BitSequence_7 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_7_Q));
    Add_And the_And (.A(BitSequence_Q), .B(Clock_Y), .Y(And_Y));
    Add_And the_And_2 (.A(BitSequence_2_Q), .B(Clock_Y), .Y(And_2_Y));
    Add_And the_And_3 (.A(BitSequence_3_Q), .B(Clock_Y), .Y(And_3_Y));
    Add_Register #(.START(4'b0000)) the_Register (.clk(clk), .reset(reset), .tick(1'b1), .W(And_2_Y), .D0(BitSequence_7_Q), .D1(BitSequence_6_Q), .D2(BitSequence_5_Q), .D3(BitSequence_4_Q), .Q0(Register_Q0), .Q1(Register_Q1), .Q2(Register_Q2), .Q3(Register_Q3));
    Add_Adder the_Adder (.CarryIn(1'b0), .A0(And_5_Y), .A1(CrossAnd_2_Y), .A2(A2_Y), .A3(A3_Y), .B0(A0_Y), .B1(A1_Y), .B2(CrossAnd_Y), .B3(And_4_Y), .S0(Adder_S0), .S1(Adder_S1), .S2(Adder_S2), .S3(Adder_S3), .Carry(Adder_Carry));
    Add_Register #(.START(4'b0000)) the_Register_2 (.clk(clk), .reset(reset), .tick(1'b1), .W(And_Y), .D0(Adder_S0), .D1(Adder_S1), .D2(Adder_S2), .D3(Adder_S3), .Q0(Register_2_Q0), .Q1(Register_2_Q1), .Q2(Register_2_Q2), .Q3(Register_2_Q3));
    Add_late #(.LATE(61), .BITS(61), .START(61'b0000000000000000000000000000000000000000000000000000000000000)) And_4_B_late_wire (.clk(clk), .reset(reset), .A(Register_2_Q3), .Y(And_4_B_late));
    Add_And the_And_4 (.A(And_3_Y), .B(And_4_B_late), .Y(And_4_Y));
    Add_late #(.LATE(79), .BITS(79), .START(79'b0000000000000000000000000000000000000000000000000000000000000000000000000000000)) Cross_5_B_late_wire (.clk(clk), .reset(reset), .A(Register_2_Q2), .Y(Cross_5_B_late));
    Add_CrossAnd the_CrossAnd (.A(And_3_Y), .B(Cross_5_B_late), .Y(CrossAnd_Y), .Z());
    Add_late #(.LATE(80), .BITS(80), .START(80'b00000000000000000000000000000000000000000000000000000000000000000000000000000000)) Cross_6_A_late_wire (.clk(clk), .reset(reset), .A(Register_2_Q1), .Y(Cross_6_A_late));
    Add_CrossAnd the_CrossAnd_2 (.A(And_3_Y), .B(Cross_6_A_late), .Y(CrossAnd_2_Y), .Z());
    Add_late #(.LATE(60), .BITS(60), .START(60'b000000000000000000000000000000000000000000000000000000000000)) And_5_B_late_wire (.clk(clk), .reset(reset), .A(Register_2_Q0), .Y(And_5_B_late));
    Add_And the_And_5 (.A(And_3_Y), .B(And_5_B_late), .Y(And_5_Y));
    Add_Lamp the_A3 (.A(Register_Q3), .Y(A3_Y), .light(light_A3));
    Add_Lamp the_A2 (.A(Register_Q2), .Y(A2_Y), .light(light_A2));
    Add_Lamp the_A1 (.A(Register_Q1), .Y(A1_Y), .light(light_A1));
    Add_Lamp the_A0 (.A(Register_Q0), .Y(A0_Y), .light(light_A0));
    Add_late #(.LATE(77), .BITS(77), .START(77'b00000000000000000000000000000000000000000000000000000000000000000000000000000)) Cross_5_A_late_wire (.clk(clk), .reset(reset), .A(Register_2_Q3), .Y(Cross_5_A_late));
    Add_Lamp the_B3 (.A(Cross_5_A_late), .Y(B3_Y), .light(light_B3));
    Add_Lamp the_B2 (.A(Register_2_Q2), .Y(B2_Y), .light(light_B2));
    Add_Lamp the_B1 (.A(Register_2_Q1), .Y(B1_Y), .light(light_B1));
    Add_late #(.LATE(78), .BITS(78), .START(78'b000000000000000000000000000000000000000000000000000000000000000000000000000000)) Cross_6_B_late_wire (.clk(clk), .reset(reset), .A(Register_2_Q0), .Y(Cross_6_B_late));
    Add_Lamp the_B0 (.A(Cross_6_B_late), .Y(B0_Y), .light(light_B0));
    assign Q3 = B3_Y;
    assign Q2 = B2_Y;
    assign Q1 = B1_Y;
    assign Q0 = B0_Y;
endmodule

module Add_Clock #(parameter BITS = 0, START = 0) (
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

module Add_BitSequence #(parameter BITS = 0, START = 0) (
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

module Add_And (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & B;
endmodule

module Add_Register #(parameter START = 0) (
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

module Add_Adder (
    input  wire CarryIn,
    input  wire A0,
    input  wire A1,
    input  wire A2,
    input  wire A3,
    input  wire B0,
    input  wire B1,
    input  wire B2,
    input  wire B3,
    output wire S0,
    output wire S1,
    output wire S2,
    output wire S3,
    output wire Carry
);
    assign {Carry, {S3, S2, S1, S0}} = {A3, A2, A1, A0} + {B3, B2, B1, B0} + CarryIn;
endmodule

module Add_late #(parameter LATE = 0, BITS = 0, START = 0) (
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

module Add_CrossAnd (
    input  wire A,
    input  wire B,
    output wire Y,
    output wire Z
);
    assign Y = A & B;
    assign Z = A;
endmodule

module Add_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule
