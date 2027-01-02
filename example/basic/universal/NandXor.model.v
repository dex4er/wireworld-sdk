// NandXor from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 4 generations in WireWorld. After a tick with reset all is as at the start.

module NandXor (
    input  wire clk,
    input  wire reset,
    input  wire A,
    input  wire B,
    output wire Y,
    output wire light_Alarm,
    output wire light_Alarm_2
);
    wire Alarm_Y;
    wire Alarm_2_Y;
    wire Nand_Y;
    wire Nand_2_Y;
    wire Nand_3_Y;
    wire Nand_4_Y;

    NandXor_Alarm #(.START(1'b0)) the_Alarm (.clk(clk), .reset(reset), .tick(1'b1), .A(A), .Y(Alarm_Y), .light(light_Alarm));
    NandXor_Alarm #(.START(1'b0)) the_Alarm_2 (.clk(clk), .reset(reset), .tick(1'b1), .A(B), .Y(Alarm_2_Y), .light(light_Alarm_2));
    NandXor_Nand the_Nand (.A(Alarm_Y), .B(Alarm_2_Y), .Y(Nand_Y));
    NandXor_Nand the_Nand_2 (.A(Alarm_Y), .B(Nand_Y), .Y(Nand_2_Y));
    NandXor_Nand the_Nand_3 (.A(Nand_Y), .B(Alarm_2_Y), .Y(Nand_3_Y));
    NandXor_Nand the_Nand_4 (.A(Nand_2_Y), .B(Nand_3_Y), .Y(Nand_4_Y));
    assign Y = Nand_4_Y;
endmodule

module NandXor_Alarm #(parameter START = 0) (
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

module NandXor_Nand (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = ~(A & B);
endmodule
