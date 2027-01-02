// Row from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.
// The signals that are on the wires at the start take 3 ticks. The ones of the inputs come after them.

module Row (
    input  wire clk,
    input  wire reset,
    output wire light_1,
    output wire light_2,
    output wire light_3,
    output wire light_4,
    output wire light_5
);
    wire Or_Y;
    wire Nimply_Y;
    wire Shift_Y;
    wire Shift_2_Y;
    wire Shift_3_Y;
    wire Or_2_Y;
    wire _1_Y;
    wire Or_3_Y;
    wire Nimply_2_Y;
    wire Shift_4_Y;
    wire Shift_5_Y;
    wire Shift_6_Y;
    wire Or_4_Y;
    wire _2_Y;
    wire Or_5_Y;
    wire Nimply_3_Y;
    wire Shift_7_Y;
    wire Shift_8_Y;
    wire Shift_9_Y;
    wire Or_6_Y;
    wire _3_Y;
    wire Or_7_Y;
    wire Nimply_4_Y;
    wire Shift_10_Y;
    wire Shift_11_Y;
    wire Shift_12_Y;
    wire Or_8_Y;
    wire _4_Y;
    wire Or_9_Y;
    wire Nimply_5_Y;
    wire Shift_13_Y;
    wire Shift_14_Y;
    wire Shift_15_Y;
    wire Or_10_Y;
    wire _5_Y;
    wire Or_A_late;
    wire Shift_A_late;
    wire Shift_2_A_late;
    wire Shift_2_Y_raw;
    wire Shift_3_A_late;
    wire Shift_3_Y_raw;
    wire Or_2_A_late;
    wire Or_2_B_late;
    wire Or_3_A_late;
    wire Or_3_B_late;
    wire Shift_5_A_late;
    wire Shift_5_Y_raw;
    wire Shift_6_A_late;
    wire Shift_6_Y_raw;
    wire Or_4_A_late;
    wire Or_4_B_late;
    wire Or_5_A_late;
    wire Or_5_B_late;
    wire Shift_8_A_late;
    wire Shift_8_Y_raw;
    wire Shift_9_A_late;
    wire Shift_9_Y_raw;
    wire Or_6_A_late;
    wire Or_6_B_late;
    wire Or_7_A_late;
    wire Or_7_B_late;
    wire Shift_11_A_late;
    wire Shift_11_Y_raw;
    wire Shift_12_A_late;
    wire Shift_12_Y_raw;
    wire Or_8_A_late;
    wire Or_8_B_late;
    wire Or_9_B_late;
    wire Shift_14_A_late;
    wire Shift_14_Y_raw;
    wire Shift_15_A_late;
    wire Shift_15_Y_raw;
    wire Or_10_A_late;
    wire Or_10_B_late;
    // How many ticks have gone by, as not everything works from the first one on.
    reg [1:0] age;
    always @(posedge clk) age <= reset ? 2'd0 : age + (age != 2'd3);

    Row_late #(.LATE(12), .BITS(12), .START(12'b000000000000)) Or_A_late_wire (.clk(clk), .reset(reset), .A(Shift_4_Y), .Y(Or_A_late));
    Row_Or the_Or (.A(Or_A_late), .B(1'b0), .Y(Or_Y));
    Row_Nimply the_Nimply (.A(Or_Y), .B(Or_2_Y), .Y(Nimply_Y));
    Row_late #(.LATE(0), .BITS(1), .START(1'b1)) Shift_A_late_wire (.clk(clk), .reset(reset), .A(Nimply_Y), .Y(Shift_A_late));
    Row_Shift #(.BITS(1), .START(1'b0)) the_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(Shift_A_late), .Y(Shift_Y));
    Row_late #(.LATE(7), .BITS(7), .START(7'b0000000)) Shift_2_A_late_wire (.clk(clk), .reset(reset), .A(Shift_Y), .Y(Shift_2_A_late));
    assign Shift_2_Y = Shift_2_Y_raw && age >= 3;
    Row_Shift #(.BITS(3), .START(3'b000)) the_Shift_2 (.clk(clk), .reset(reset), .tick(age >= 3), .A(Shift_2_A_late), .Y(Shift_2_Y_raw));
    Row_late #(.LATE(4), .BITS(4), .START(4'b0000)) Shift_3_A_late_wire (.clk(clk), .reset(reset), .A(Shift_2_Y), .Y(Shift_3_A_late));
    assign Shift_3_Y = Shift_3_Y_raw && age >= 3;
    Row_Shift #(.BITS(4), .START(4'b0000)) the_Shift_3 (.clk(clk), .reset(reset), .tick(age >= 3), .A(Shift_3_A_late), .Y(Shift_3_Y_raw));
    Row_late #(.LATE(2), .BITS(2), .START(2'b00)) Or_2_A_late_wire (.clk(clk), .reset(reset), .A(Shift_2_Y), .Y(Or_2_A_late));
    Row_late #(.LATE(7), .BITS(7), .START(7'b0000000)) Or_2_B_late_wire (.clk(clk), .reset(reset), .A(Shift_3_Y), .Y(Or_2_B_late));
    Row_Or the_Or_2 (.A(Or_2_A_late), .B(Or_2_B_late), .Y(Or_2_Y));
    Row_Lamp the_1 (.A(Shift_Y), .Y(_1_Y), .light(light_1));
    Row_late #(.LATE(12), .BITS(12), .START(12'b000000000000)) Or_3_A_late_wire (.clk(clk), .reset(reset), .A(Shift_7_Y), .Y(Or_3_A_late));
    Row_late #(.LATE(12), .BITS(12), .START(12'b000000000000)) Or_3_B_late_wire (.clk(clk), .reset(reset), .A(Shift_Y), .Y(Or_3_B_late));
    Row_Or the_Or_3 (.A(Or_3_A_late), .B(Or_3_B_late), .Y(Or_3_Y));
    Row_Nimply the_Nimply_2 (.A(Or_3_Y), .B(Or_4_Y), .Y(Nimply_2_Y));
    Row_Shift #(.BITS(1), .START(1'b0)) the_Shift_4 (.clk(clk), .reset(reset), .tick(1'b1), .A(Nimply_2_Y), .Y(Shift_4_Y));
    Row_late #(.LATE(7), .BITS(7), .START(7'b0000000)) Shift_5_A_late_wire (.clk(clk), .reset(reset), .A(Shift_4_Y), .Y(Shift_5_A_late));
    assign Shift_5_Y = Shift_5_Y_raw && age >= 3;
    Row_Shift #(.BITS(3), .START(3'b000)) the_Shift_5 (.clk(clk), .reset(reset), .tick(age >= 3), .A(Shift_5_A_late), .Y(Shift_5_Y_raw));
    Row_late #(.LATE(4), .BITS(4), .START(4'b0000)) Shift_6_A_late_wire (.clk(clk), .reset(reset), .A(Shift_5_Y), .Y(Shift_6_A_late));
    assign Shift_6_Y = Shift_6_Y_raw && age >= 3;
    Row_Shift #(.BITS(4), .START(4'b0000)) the_Shift_6 (.clk(clk), .reset(reset), .tick(age >= 3), .A(Shift_6_A_late), .Y(Shift_6_Y_raw));
    Row_late #(.LATE(2), .BITS(2), .START(2'b00)) Or_4_A_late_wire (.clk(clk), .reset(reset), .A(Shift_5_Y), .Y(Or_4_A_late));
    Row_late #(.LATE(7), .BITS(7), .START(7'b0000000)) Or_4_B_late_wire (.clk(clk), .reset(reset), .A(Shift_6_Y), .Y(Or_4_B_late));
    Row_Or the_Or_4 (.A(Or_4_A_late), .B(Or_4_B_late), .Y(Or_4_Y));
    Row_Lamp the_2 (.A(Shift_4_Y), .Y(_2_Y), .light(light_2));
    Row_late #(.LATE(12), .BITS(12), .START(12'b000000000000)) Or_5_A_late_wire (.clk(clk), .reset(reset), .A(Shift_10_Y), .Y(Or_5_A_late));
    Row_late #(.LATE(12), .BITS(12), .START(12'b000000000000)) Or_5_B_late_wire (.clk(clk), .reset(reset), .A(Shift_4_Y), .Y(Or_5_B_late));
    Row_Or the_Or_5 (.A(Or_5_A_late), .B(Or_5_B_late), .Y(Or_5_Y));
    Row_Nimply the_Nimply_3 (.A(Or_5_Y), .B(Or_6_Y), .Y(Nimply_3_Y));
    Row_Shift #(.BITS(1), .START(1'b0)) the_Shift_7 (.clk(clk), .reset(reset), .tick(1'b1), .A(Nimply_3_Y), .Y(Shift_7_Y));
    Row_late #(.LATE(7), .BITS(7), .START(7'b0000000)) Shift_8_A_late_wire (.clk(clk), .reset(reset), .A(Shift_7_Y), .Y(Shift_8_A_late));
    assign Shift_8_Y = Shift_8_Y_raw && age >= 3;
    Row_Shift #(.BITS(3), .START(3'b000)) the_Shift_8 (.clk(clk), .reset(reset), .tick(age >= 3), .A(Shift_8_A_late), .Y(Shift_8_Y_raw));
    Row_late #(.LATE(4), .BITS(4), .START(4'b0000)) Shift_9_A_late_wire (.clk(clk), .reset(reset), .A(Shift_8_Y), .Y(Shift_9_A_late));
    assign Shift_9_Y = Shift_9_Y_raw && age >= 3;
    Row_Shift #(.BITS(4), .START(4'b0000)) the_Shift_9 (.clk(clk), .reset(reset), .tick(age >= 3), .A(Shift_9_A_late), .Y(Shift_9_Y_raw));
    Row_late #(.LATE(2), .BITS(2), .START(2'b00)) Or_6_A_late_wire (.clk(clk), .reset(reset), .A(Shift_8_Y), .Y(Or_6_A_late));
    Row_late #(.LATE(7), .BITS(7), .START(7'b0000000)) Or_6_B_late_wire (.clk(clk), .reset(reset), .A(Shift_9_Y), .Y(Or_6_B_late));
    Row_Or the_Or_6 (.A(Or_6_A_late), .B(Or_6_B_late), .Y(Or_6_Y));
    Row_Lamp the_3 (.A(Shift_7_Y), .Y(_3_Y), .light(light_3));
    Row_late #(.LATE(12), .BITS(12), .START(12'b000000000000)) Or_7_A_late_wire (.clk(clk), .reset(reset), .A(Shift_13_Y), .Y(Or_7_A_late));
    Row_late #(.LATE(12), .BITS(12), .START(12'b000000000000)) Or_7_B_late_wire (.clk(clk), .reset(reset), .A(Shift_7_Y), .Y(Or_7_B_late));
    Row_Or the_Or_7 (.A(Or_7_A_late), .B(Or_7_B_late), .Y(Or_7_Y));
    Row_Nimply the_Nimply_4 (.A(Or_7_Y), .B(Or_8_Y), .Y(Nimply_4_Y));
    Row_Shift #(.BITS(1), .START(1'b0)) the_Shift_10 (.clk(clk), .reset(reset), .tick(1'b1), .A(Nimply_4_Y), .Y(Shift_10_Y));
    Row_late #(.LATE(7), .BITS(7), .START(7'b0000000)) Shift_11_A_late_wire (.clk(clk), .reset(reset), .A(Shift_10_Y), .Y(Shift_11_A_late));
    assign Shift_11_Y = Shift_11_Y_raw && age >= 3;
    Row_Shift #(.BITS(3), .START(3'b000)) the_Shift_11 (.clk(clk), .reset(reset), .tick(age >= 3), .A(Shift_11_A_late), .Y(Shift_11_Y_raw));
    Row_late #(.LATE(4), .BITS(4), .START(4'b0000)) Shift_12_A_late_wire (.clk(clk), .reset(reset), .A(Shift_11_Y), .Y(Shift_12_A_late));
    assign Shift_12_Y = Shift_12_Y_raw && age >= 3;
    Row_Shift #(.BITS(4), .START(4'b0000)) the_Shift_12 (.clk(clk), .reset(reset), .tick(age >= 3), .A(Shift_12_A_late), .Y(Shift_12_Y_raw));
    Row_late #(.LATE(2), .BITS(2), .START(2'b00)) Or_8_A_late_wire (.clk(clk), .reset(reset), .A(Shift_11_Y), .Y(Or_8_A_late));
    Row_late #(.LATE(7), .BITS(7), .START(7'b0000000)) Or_8_B_late_wire (.clk(clk), .reset(reset), .A(Shift_12_Y), .Y(Or_8_B_late));
    Row_Or the_Or_8 (.A(Or_8_A_late), .B(Or_8_B_late), .Y(Or_8_Y));
    Row_Lamp the_4 (.A(Shift_10_Y), .Y(_4_Y), .light(light_4));
    Row_late #(.LATE(12), .BITS(12), .START(12'b000000000000)) Or_9_B_late_wire (.clk(clk), .reset(reset), .A(Shift_10_Y), .Y(Or_9_B_late));
    Row_Or the_Or_9 (.A(1'b0), .B(Or_9_B_late), .Y(Or_9_Y));
    Row_Nimply the_Nimply_5 (.A(Or_9_Y), .B(Or_10_Y), .Y(Nimply_5_Y));
    Row_Shift #(.BITS(1), .START(1'b0)) the_Shift_13 (.clk(clk), .reset(reset), .tick(1'b1), .A(Nimply_5_Y), .Y(Shift_13_Y));
    Row_late #(.LATE(7), .BITS(7), .START(7'b0000000)) Shift_14_A_late_wire (.clk(clk), .reset(reset), .A(Shift_13_Y), .Y(Shift_14_A_late));
    assign Shift_14_Y = Shift_14_Y_raw && age >= 3;
    Row_Shift #(.BITS(3), .START(3'b000)) the_Shift_14 (.clk(clk), .reset(reset), .tick(age >= 3), .A(Shift_14_A_late), .Y(Shift_14_Y_raw));
    Row_late #(.LATE(4), .BITS(4), .START(4'b0000)) Shift_15_A_late_wire (.clk(clk), .reset(reset), .A(Shift_14_Y), .Y(Shift_15_A_late));
    assign Shift_15_Y = Shift_15_Y_raw && age >= 3;
    Row_Shift #(.BITS(4), .START(4'b0000)) the_Shift_15 (.clk(clk), .reset(reset), .tick(age >= 3), .A(Shift_15_A_late), .Y(Shift_15_Y_raw));
    Row_late #(.LATE(2), .BITS(2), .START(2'b00)) Or_10_A_late_wire (.clk(clk), .reset(reset), .A(Shift_14_Y), .Y(Or_10_A_late));
    Row_late #(.LATE(7), .BITS(7), .START(7'b0000000)) Or_10_B_late_wire (.clk(clk), .reset(reset), .A(Shift_15_Y), .Y(Or_10_B_late));
    Row_Or the_Or_10 (.A(Or_10_A_late), .B(Or_10_B_late), .Y(Or_10_Y));
    Row_Lamp the_5 (.A(Shift_13_Y), .Y(_5_Y), .light(light_5));
endmodule

module Row_late #(parameter LATE = 0, BITS = 0, START = 0) (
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

module Row_Or (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A | B;
endmodule

module Row_Nimply (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & ~B;
endmodule

module Row_Shift #(parameter BITS = 0, START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire A,
    output wire Y
);
    reg [BITS-1:0] kept;
    assign Y = kept[0];
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= {A, kept} >> 1;
endmodule

module Row_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule
