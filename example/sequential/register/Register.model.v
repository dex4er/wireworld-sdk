// Register from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.
// The signals that are on the wires at the start take 36 ticks. The ones of the inputs come after them.

module Register (
    input  wire clk,
    input  wire reset,
    input  wire C,
    input  wire D3,
    input  wire D2,
    input  wire D1,
    input  wire D0,
    output wire Q3,
    output wire Q2,
    output wire Q1,
    output wire Q0,
    output wire light_1,
    output wire light_2,
    output wire light_4,
    output wire light_8
);
    wire FlipFlopD_Q;
    wire _8_Y;
    wire FlipFlopD_2_Q;
    wire _4_Y;
    wire FlipFlopD_3_Q;
    wire _2_Y;
    wire FlipFlopD_4_Q;
    wire _1_Y;
    wire Cross_B_late;
    wire Cross_A_late;
    wire Cross_2_B_late;
    wire Cross_3_B_late;
    wire Cross_4_B_late;

    Register_late #(.LATE(0), .BITS(36), .START(36'b110001000100000001000101100000100000)) Cross_B_late_wire (.clk(clk), .reset(reset), .A(D3), .Y(Cross_B_late));
    Register_late #(.LATE(0), .BITS(33), .START(33'b100000000000001000000000000010000)) Cross_A_late_wire (.clk(clk), .reset(reset), .A(C), .Y(Cross_A_late));
    Register_FlipFlopD #(.START(1'b0)) the_FlipFlopD (.clk(clk), .reset(reset), .tick(1'b1), .D(Cross_B_late), .C(Cross_A_late), .Q(FlipFlopD_Q));
    Register_Lamp the_8 (.A(FlipFlopD_Q), .Y(_8_Y), .light(light_8));
    Register_late #(.LATE(0), .BITS(32), .START(32'b10100000110110000010010110010100)) Cross_2_B_late_wire (.clk(clk), .reset(reset), .A(D2), .Y(Cross_2_B_late));
    Register_FlipFlopD #(.START(1'b0)) the_FlipFlopD_2 (.clk(clk), .reset(reset), .tick(1'b1), .D(Cross_2_B_late), .C(Cross_A_late), .Q(FlipFlopD_2_Q));
    Register_Lamp the_4 (.A(FlipFlopD_2_Q), .Y(_4_Y), .light(light_4));
    Register_late #(.LATE(0), .BITS(34), .START(34'b1000111011011100111010001011000001)) Cross_3_B_late_wire (.clk(clk), .reset(reset), .A(D1), .Y(Cross_3_B_late));
    Register_FlipFlopD #(.START(1'b0)) the_FlipFlopD_3 (.clk(clk), .reset(reset), .tick(1'b1), .D(Cross_3_B_late), .C(Cross_A_late), .Q(FlipFlopD_3_Q));
    Register_Lamp the_2 (.A(FlipFlopD_3_Q), .Y(_2_Y), .light(light_2));
    Register_late #(.LATE(0), .BITS(32), .START(32'b11101011000000101111011100111011)) Cross_4_B_late_wire (.clk(clk), .reset(reset), .A(D0), .Y(Cross_4_B_late));
    Register_FlipFlopD #(.START(1'b0)) the_FlipFlopD_4 (.clk(clk), .reset(reset), .tick(1'b1), .D(Cross_4_B_late), .C(Cross_A_late), .Q(FlipFlopD_4_Q));
    Register_Lamp the_1 (.A(FlipFlopD_4_Q), .Y(_1_Y), .light(light_1));
    assign Q3 = _8_Y;
    assign Q2 = _4_Y;
    assign Q1 = _2_Y;
    assign Q0 = _1_Y;
endmodule

module Register_late #(parameter LATE = 0, BITS = 0, START = 0) (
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

module Register_FlipFlopD #(parameter START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire D,
    input  wire C,
    output wire Q
);
    reg kept;
    assign Q = kept;
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= C ? D : kept;
endmodule

module Register_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule
