// FullAdder from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 5 generations in WireWorld. After a tick with reset all is as at the start.

module FullAdder (
    input  wire clk,
    input  wire reset,
    input  wire CarryIn,
    input  wire A,
    input  wire B,
    output wire Sum,
    output wire Carry,
    output wire light_Alarm,
    output wire light_Alarm_2,
    output wire light_Alarm_3,
    output wire light_Alarm_4,
    output wire light_Alarm_5
);
    wire HalfAdder_Sum;
    wire HalfAdder_Carry;
    wire HalfAdder_2_Sum;
    wire HalfAdder_2_Carry;
    wire Or_Y;
    wire Alarm_Y;
    wire Alarm_2_Y;
    wire Alarm_3_Y;
    wire Alarm_4_Y;
    wire Alarm_5_Y;

    FullAdder_HalfAdder the_HalfAdder (.A(Alarm_Y), .B(Alarm_2_Y), .Sum(HalfAdder_Sum), .Carry(HalfAdder_Carry));
    FullAdder_HalfAdder the_HalfAdder_2 (.A(Alarm_3_Y), .B(HalfAdder_Sum), .Sum(HalfAdder_2_Sum), .Carry(HalfAdder_2_Carry));
    FullAdder_Or the_Or (.A(HalfAdder_2_Carry), .B(HalfAdder_Carry), .Y(Or_Y));
    FullAdder_Alarm #(.START(1'b0)) the_Alarm (.clk(clk), .reset(reset), .tick(1'b1), .A(A), .Y(Alarm_Y), .light(light_Alarm));
    FullAdder_Alarm #(.START(1'b0)) the_Alarm_2 (.clk(clk), .reset(reset), .tick(1'b1), .A(B), .Y(Alarm_2_Y), .light(light_Alarm_2));
    FullAdder_Alarm #(.START(1'b0)) the_Alarm_3 (.clk(clk), .reset(reset), .tick(1'b1), .A(CarryIn), .Y(Alarm_3_Y), .light(light_Alarm_3));
    FullAdder_Alarm #(.START(1'b0)) the_Alarm_4 (.clk(clk), .reset(reset), .tick(1'b1), .A(HalfAdder_2_Sum), .Y(Alarm_4_Y), .light(light_Alarm_4));
    FullAdder_Alarm #(.START(1'b0)) the_Alarm_5 (.clk(clk), .reset(reset), .tick(1'b1), .A(Or_Y), .Y(Alarm_5_Y), .light(light_Alarm_5));
    assign Sum = Alarm_4_Y;
    assign Carry = Alarm_5_Y;
endmodule

module FullAdder_HalfAdder (
    input  wire A,
    input  wire B,
    output wire Sum,
    output wire Carry
);
    wire [3:0] Sum_for = 4'b0110;
    assign Sum = Sum_for[{B, A}];
    wire [3:0] Carry_for = 4'b1000;
    assign Carry = Carry_for[{B, A}];
endmodule

module FullAdder_Or (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A | B;
endmodule

module FullAdder_Alarm #(parameter START = 0) (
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
