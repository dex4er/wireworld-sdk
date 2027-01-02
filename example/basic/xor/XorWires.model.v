// XorWires from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 5 generations in WireWorld. After a tick with reset all is as at the start.

module XorWires (
    input  wire clk,
    input  wire reset,
    input  wire A,
    input  wire B,
    output wire Y,
    output wire light_Alarm,
    output wire light_Alarm_2,
    output wire light_Alarm_3
);
    wire Xor_Y;
    wire Alarm_Y;
    wire Alarm_2_Y;
    wire Alarm_3_Y;

    XorWires_Xor the_Xor (.A(Alarm_Y), .B(Alarm_2_Y), .Y(Xor_Y));
    XorWires_Alarm #(.START(1'b0)) the_Alarm (.clk(clk), .reset(reset), .tick(1'b1), .A(A), .Y(Alarm_Y), .light(light_Alarm));
    XorWires_Alarm #(.START(1'b0)) the_Alarm_2 (.clk(clk), .reset(reset), .tick(1'b1), .A(B), .Y(Alarm_2_Y), .light(light_Alarm_2));
    XorWires_Alarm #(.START(1'b0)) the_Alarm_3 (.clk(clk), .reset(reset), .tick(1'b1), .A(Xor_Y), .Y(Alarm_3_Y), .light(light_Alarm_3));
    assign Y = Alarm_3_Y;
endmodule

module XorWires_Xor (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A ^ B;
endmodule

module XorWires_Alarm #(parameter START = 0) (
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
