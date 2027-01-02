// Random from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Random (
    input  wire clk,
    input  wire reset,
    output wire Q,
    output wire light_1,
    output wire light_2,
    output wire light_4,
    output wire light_8
);
    wire Clock_Y;
    wire Xor_Y;
    wire Not_Y;
    wire FlipFlopD_Q;
    wire _8_Y;
    wire FlipFlopD_2_Q;
    wire _4_Y;
    wire FlipFlopD_3_Q;
    wire _2_Y;
    wire FlipFlopD_4_Q;
    wire _1_Y;
    wire Clock_Y_raw;
    wire Xor_A_late;
    wire Xor_B_late;
    wire FlipFlopD_2_D_late;
    wire FlipFlopD_3_D_late;
    // For what works only once in 44 ticks.
    reg [5:0] turn_44;
    wire tick_44 = turn_44 == 0;
    always @(posedge clk) turn_44 <= reset ? 6'd0 : turn_44 == 6'd43 ? 6'd0 : turn_44 + 1'b1;

    assign Clock_Y = Clock_Y_raw && tick_44;
    Random_Clock the_Clock (.Y(Clock_Y_raw));
    Random_late #(.LATE(29), .BITS(29), .START(29'b00000000000000000000000000000)) Xor_A_late_wire (.clk(clk), .reset(reset), .A(FlipFlopD_4_Q), .Y(Xor_A_late));
    Random_late #(.LATE(17), .BITS(17), .START(17'b00000000000000000)) Xor_B_late_wire (.clk(clk), .reset(reset), .A(FlipFlopD_3_Q), .Y(Xor_B_late));
    Random_Xor the_Xor (.A(Xor_A_late), .B(Xor_B_late), .Y(Xor_Y));
    Random_Not the_Not (.A(Xor_Y), .Y(Not_Y));
    Random_FlipFlopD #(.START(1'b0)) the_FlipFlopD (.clk(clk), .reset(reset), .tick(1'b1), .D(Not_Y), .C(Clock_Y), .Q(FlipFlopD_Q));
    Random_Lamp the_8 (.A(FlipFlopD_Q), .Y(_8_Y), .light(light_8));
    Random_late #(.LATE(12), .BITS(12), .START(12'b000000000000)) FlipFlopD_2_D_late_wire (.clk(clk), .reset(reset), .A(FlipFlopD_Q), .Y(FlipFlopD_2_D_late));
    Random_FlipFlopD #(.START(1'b0)) the_FlipFlopD_2 (.clk(clk), .reset(reset), .tick(1'b1), .D(FlipFlopD_2_D_late), .C(Clock_Y), .Q(FlipFlopD_2_Q));
    Random_Lamp the_4 (.A(FlipFlopD_2_Q), .Y(_4_Y), .light(light_4));
    Random_late #(.LATE(6), .BITS(6), .START(6'b000000)) FlipFlopD_3_D_late_wire (.clk(clk), .reset(reset), .A(FlipFlopD_2_Q), .Y(FlipFlopD_3_D_late));
    Random_FlipFlopD #(.START(1'b0)) the_FlipFlopD_3 (.clk(clk), .reset(reset), .tick(1'b1), .D(FlipFlopD_3_D_late), .C(Clock_Y), .Q(FlipFlopD_3_Q));
    Random_Lamp the_2 (.A(FlipFlopD_3_Q), .Y(_2_Y), .light(light_2));
    Random_FlipFlopD #(.START(1'b0)) the_FlipFlopD_4 (.clk(clk), .reset(reset), .tick(1'b1), .D(FlipFlopD_3_Q), .C(Clock_Y), .Q(FlipFlopD_4_Q));
    Random_Lamp the_1 (.A(FlipFlopD_4_Q), .Y(_1_Y), .light(light_1));
    assign Q = FlipFlopD_4_Q;
endmodule

module Random_Clock (
    output wire Y
);
    assign Y = 1'b1;
endmodule

module Random_late #(parameter LATE = 0, BITS = 0, START = 0) (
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

module Random_Xor (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A ^ B;
endmodule

module Random_Not (
    input  wire A,
    output wire Y
);
    assign Y = ~A;
endmodule

module Random_FlipFlopD #(parameter START = 0) (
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

module Random_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule
