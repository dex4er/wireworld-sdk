// NorFullAdder from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module NorFullAdder (
    input  wire clk,
    input  wire reset,
    input  wire CarryIn,
    input  wire A,
    input  wire B,
    output wire Sum,
    output wire Carry,
    output wire light_Alarm,
    output wire light_Alarm_2,
    output wire light_Alarm_3
);
    wire First_Nor_Y;
    wire First_Nor_2_Y;
    wire First_Nor_3_Y;
    wire First_Nor_4_Y;
    wire Second_Nor_Y;
    wire Second_Nor_2_Y;
    wire Second_Nor_3_Y;
    wire Second_Nor_4_Y;
    wire Alarm_Y;
    wire Alarm_2_Y;
    wire Alarm_3_Y;
    wire Nor_Y;

    NorFullAdder_Nor the_First_Nor (.A(Alarm_Y), .B(Alarm_2_Y), .Y(First_Nor_Y));
    NorFullAdder_Nor the_First_Nor_2 (.A(Alarm_Y), .B(First_Nor_Y), .Y(First_Nor_2_Y));
    NorFullAdder_Nor the_First_Nor_3 (.A(First_Nor_Y), .B(Alarm_2_Y), .Y(First_Nor_3_Y));
    NorFullAdder_Nor the_First_Nor_4 (.A(First_Nor_2_Y), .B(First_Nor_3_Y), .Y(First_Nor_4_Y));
    NorFullAdder_Nor the_Second_Nor (.A(Alarm_3_Y), .B(First_Nor_4_Y), .Y(Second_Nor_Y));
    NorFullAdder_Nor the_Second_Nor_2 (.A(Alarm_3_Y), .B(Second_Nor_Y), .Y(Second_Nor_2_Y));
    NorFullAdder_Nor the_Second_Nor_3 (.A(Second_Nor_Y), .B(First_Nor_4_Y), .Y(Second_Nor_3_Y));
    NorFullAdder_Nor the_Second_Nor_4 (.A(Second_Nor_2_Y), .B(Second_Nor_3_Y), .Y(Second_Nor_4_Y));
    NorFullAdder_Alarm #(.START(1'b0)) the_Alarm (.clk(clk), .reset(reset), .tick(1'b1), .A(A), .Y(Alarm_Y), .light(light_Alarm));
    NorFullAdder_Alarm #(.START(1'b0)) the_Alarm_2 (.clk(clk), .reset(reset), .tick(1'b1), .A(B), .Y(Alarm_2_Y), .light(light_Alarm_2));
    NorFullAdder_Alarm #(.START(1'b0)) the_Alarm_3 (.clk(clk), .reset(reset), .tick(1'b1), .A(CarryIn), .Y(Alarm_3_Y), .light(light_Alarm_3));
    NorFullAdder_Nor the_Nor (.A(Second_Nor_Y), .B(First_Nor_Y), .Y(Nor_Y));
    assign Sum = Second_Nor_4_Y;
    assign Carry = Nor_Y;
endmodule

module NorFullAdder_Nor (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = ~(A | B);
endmodule

module NorFullAdder_Alarm #(parameter START = 0) (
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
