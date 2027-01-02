// Junction from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.
// The signals that are on the wires at the start take 2 ticks. The ones of the inputs come after them.

module Junction (
    input  wire clk,
    input  wire reset,
    output wire light_1,
    output wire light_2,
    output wire light_3,
    output wire light_4
);
    wire NotAllEqual_Y;
    wire Nimply_Y;
    wire Shift_Y;
    wire Shift_2_Y;
    wire Shift_3_Y;
    wire Or_Y;
    wire Shift_4_Y;
    wire _4_Y;
    wire Or_2_Y;
    wire Nimply_2_Y;
    wire Shift_5_Y;
    wire Shift_6_Y;
    wire Shift_7_Y;
    wire Or_3_Y;
    wire _1_Y;
    wire Or_4_Y;
    wire Nimply_3_Y;
    wire Shift_8_Y;
    wire Shift_9_Y;
    wire Shift_10_Y;
    wire Or_5_Y;
    wire _2_Y;
    wire Or_6_Y;
    wire Nimply_4_Y;
    wire Shift_11_Y;
    wire Shift_12_Y;
    wire Shift_13_Y;
    wire Or_7_Y;
    wire _3_Y;
    wire Cross_B_late;
    wire NotAllEqual_B_late;
    wire NotAllEqual_C_late;
    wire Shift_2_A_late;
    wire Shift_2_Y_raw;
    wire Shift_3_A_late;
    wire Shift_3_Y_raw;
    wire Or_B_late;
    wire Or_2_A_late;
    wire Shift_5_A_late;
    wire Shift_6_A_late;
    wire Shift_6_Y_raw;
    wire Shift_7_A_late;
    wire Shift_7_Y_raw;
    wire Or_3_A_late;
    wire Or_3_B_late;
    wire Or_4_B_late;
    wire Shift_9_A_late;
    wire Shift_9_Y_raw;
    wire Shift_10_A_late;
    wire Shift_10_Y_raw;
    wire Or_5_A_late;
    wire Or_5_B_late;
    wire Cross_A_late;
    wire Shift_12_A_late;
    wire Shift_12_Y_raw;
    wire Shift_13_A_late;
    wire Shift_13_Y_raw;
    wire Or_7_B_late;
    // How many ticks have gone by, as not everything works from the first one on.
    reg [1:0] age;
    always @(posedge clk) age <= reset ? 2'd0 : age + (age != 2'd2);

    Junction_late #(.LATE(8), .BITS(8), .START(8'b00000000)) Cross_B_late_wire (.clk(clk), .reset(reset), .A(Shift_8_Y), .Y(Cross_B_late));
    Junction_late #(.LATE(11), .BITS(11), .START(11'b00000000000)) NotAllEqual_B_late_wire (.clk(clk), .reset(reset), .A(Shift_11_Y), .Y(NotAllEqual_B_late));
    Junction_late #(.LATE(7), .BITS(7), .START(7'b0000000)) NotAllEqual_C_late_wire (.clk(clk), .reset(reset), .A(Shift_5_Y), .Y(NotAllEqual_C_late));
    Junction_NotAllEqual the_NotAllEqual (.A(Cross_B_late), .B(NotAllEqual_B_late), .C(NotAllEqual_C_late), .Y(NotAllEqual_Y));
    Junction_Nimply the_Nimply (.A(NotAllEqual_Y), .B(Or_Y), .Y(Nimply_Y));
    Junction_Shift #(.BITS(1), .START(1'b0)) the_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(Nimply_Y), .Y(Shift_Y));
    Junction_late #(.LATE(11), .BITS(11), .START(11'b00000000000)) Shift_2_A_late_wire (.clk(clk), .reset(reset), .A(Shift_Y), .Y(Shift_2_A_late));
    assign Shift_2_Y = Shift_2_Y_raw && age >= 2;
    Junction_Shift #(.BITS(1), .START(1'b0)) the_Shift_2 (.clk(clk), .reset(reset), .tick(age >= 2), .A(Shift_2_A_late), .Y(Shift_2_Y_raw));
    Junction_late #(.LATE(2), .BITS(2), .START(2'b00)) Shift_3_A_late_wire (.clk(clk), .reset(reset), .A(Shift_2_Y), .Y(Shift_3_A_late));
    assign Shift_3_Y = Shift_3_Y_raw && age >= 2;
    Junction_Shift #(.BITS(9), .START(9'b000000000)) the_Shift_3 (.clk(clk), .reset(reset), .tick(age >= 2), .A(Shift_3_A_late), .Y(Shift_3_Y_raw));
    Junction_late #(.LATE(2), .BITS(2), .START(2'b00)) Or_B_late_wire (.clk(clk), .reset(reset), .A(Shift_3_Y), .Y(Or_B_late));
    Junction_Or the_Or (.A(Shift_2_Y), .B(Or_B_late), .Y(Or_Y));
    Junction_Shift #(.BITS(1), .START(1'b0)) the_Shift_4 (.clk(clk), .reset(reset), .tick(1'b1), .A(Nimply_Y), .Y(Shift_4_Y));
    Junction_Lamp the_4 (.A(Shift_Y), .Y(_4_Y), .light(light_4));
    Junction_late #(.LATE(17), .BITS(17), .START(17'b00000000000000000)) Or_2_A_late_wire (.clk(clk), .reset(reset), .A(Shift_Y), .Y(Or_2_A_late));
    Junction_Or the_Or_2 (.A(Or_2_A_late), .B(1'b0), .Y(Or_2_Y));
    Junction_Nimply the_Nimply_2 (.A(Or_2_Y), .B(Or_3_Y), .Y(Nimply_2_Y));
    Junction_late #(.LATE(0), .BITS(1), .START(1'b1)) Shift_5_A_late_wire (.clk(clk), .reset(reset), .A(Nimply_2_Y), .Y(Shift_5_A_late));
    Junction_Shift #(.BITS(1), .START(1'b0)) the_Shift_5 (.clk(clk), .reset(reset), .tick(1'b1), .A(Shift_5_A_late), .Y(Shift_5_Y));
    Junction_late #(.LATE(7), .BITS(7), .START(7'b0000000)) Shift_6_A_late_wire (.clk(clk), .reset(reset), .A(Shift_5_Y), .Y(Shift_6_A_late));
    assign Shift_6_Y = Shift_6_Y_raw && age >= 2;
    Junction_Shift #(.BITS(3), .START(3'b000)) the_Shift_6 (.clk(clk), .reset(reset), .tick(age >= 2), .A(Shift_6_A_late), .Y(Shift_6_Y_raw));
    Junction_late #(.LATE(4), .BITS(4), .START(4'b0000)) Shift_7_A_late_wire (.clk(clk), .reset(reset), .A(Shift_6_Y), .Y(Shift_7_A_late));
    assign Shift_7_Y = Shift_7_Y_raw && age >= 2;
    Junction_Shift #(.BITS(4), .START(4'b0000)) the_Shift_7 (.clk(clk), .reset(reset), .tick(age >= 2), .A(Shift_7_A_late), .Y(Shift_7_Y_raw));
    Junction_late #(.LATE(2), .BITS(2), .START(2'b00)) Or_3_A_late_wire (.clk(clk), .reset(reset), .A(Shift_6_Y), .Y(Or_3_A_late));
    Junction_late #(.LATE(7), .BITS(7), .START(7'b0000000)) Or_3_B_late_wire (.clk(clk), .reset(reset), .A(Shift_7_Y), .Y(Or_3_B_late));
    Junction_Or the_Or_3 (.A(Or_3_A_late), .B(Or_3_B_late), .Y(Or_3_Y));
    Junction_Lamp the_1 (.A(Shift_5_Y), .Y(_1_Y), .light(light_1));
    Junction_late #(.LATE(16), .BITS(16), .START(16'b0000000000000000)) Or_4_B_late_wire (.clk(clk), .reset(reset), .A(Shift_Y), .Y(Or_4_B_late));
    Junction_Or the_Or_4 (.A(1'b0), .B(Or_4_B_late), .Y(Or_4_Y));
    Junction_Nimply the_Nimply_3 (.A(Or_4_Y), .B(Or_5_Y), .Y(Nimply_3_Y));
    Junction_Shift #(.BITS(1), .START(1'b0)) the_Shift_8 (.clk(clk), .reset(reset), .tick(1'b1), .A(Nimply_3_Y), .Y(Shift_8_Y));
    Junction_late #(.LATE(7), .BITS(7), .START(7'b0000000)) Shift_9_A_late_wire (.clk(clk), .reset(reset), .A(Shift_8_Y), .Y(Shift_9_A_late));
    assign Shift_9_Y = Shift_9_Y_raw && age >= 2;
    Junction_Shift #(.BITS(3), .START(3'b000)) the_Shift_9 (.clk(clk), .reset(reset), .tick(age >= 2), .A(Shift_9_A_late), .Y(Shift_9_Y_raw));
    Junction_late #(.LATE(4), .BITS(4), .START(4'b0000)) Shift_10_A_late_wire (.clk(clk), .reset(reset), .A(Shift_9_Y), .Y(Shift_10_A_late));
    assign Shift_10_Y = Shift_10_Y_raw && age >= 2;
    Junction_Shift #(.BITS(4), .START(4'b0000)) the_Shift_10 (.clk(clk), .reset(reset), .tick(age >= 2), .A(Shift_10_A_late), .Y(Shift_10_Y_raw));
    Junction_late #(.LATE(2), .BITS(2), .START(2'b00)) Or_5_A_late_wire (.clk(clk), .reset(reset), .A(Shift_9_Y), .Y(Or_5_A_late));
    Junction_late #(.LATE(7), .BITS(7), .START(7'b0000000)) Or_5_B_late_wire (.clk(clk), .reset(reset), .A(Shift_10_Y), .Y(Or_5_B_late));
    Junction_Or the_Or_5 (.A(Or_5_A_late), .B(Or_5_B_late), .Y(Or_5_Y));
    Junction_Lamp the_2 (.A(Shift_8_Y), .Y(_2_Y), .light(light_2));
    Junction_late #(.LATE(13), .BITS(13), .START(13'b0000000000000)) Cross_A_late_wire (.clk(clk), .reset(reset), .A(Shift_4_Y), .Y(Cross_A_late));
    Junction_Or the_Or_6 (.A(1'b0), .B(Cross_A_late), .Y(Or_6_Y));
    Junction_Nimply the_Nimply_4 (.A(Or_6_Y), .B(Or_7_Y), .Y(Nimply_4_Y));
    Junction_Shift #(.BITS(1), .START(1'b0)) the_Shift_11 (.clk(clk), .reset(reset), .tick(1'b1), .A(Nimply_4_Y), .Y(Shift_11_Y));
    Junction_late #(.LATE(11), .BITS(11), .START(11'b00000000000)) Shift_12_A_late_wire (.clk(clk), .reset(reset), .A(Shift_11_Y), .Y(Shift_12_A_late));
    assign Shift_12_Y = Shift_12_Y_raw && age >= 2;
    Junction_Shift #(.BITS(1), .START(1'b0)) the_Shift_12 (.clk(clk), .reset(reset), .tick(age >= 2), .A(Shift_12_A_late), .Y(Shift_12_Y_raw));
    Junction_late #(.LATE(4), .BITS(4), .START(4'b0000)) Shift_13_A_late_wire (.clk(clk), .reset(reset), .A(Shift_12_Y), .Y(Shift_13_A_late));
    assign Shift_13_Y = Shift_13_Y_raw && age >= 2;
    Junction_Shift #(.BITS(5), .START(5'b00000)) the_Shift_13 (.clk(clk), .reset(reset), .tick(age >= 2), .A(Shift_13_A_late), .Y(Shift_13_Y_raw));
    Junction_late #(.LATE(4), .BITS(4), .START(4'b0000)) Or_7_B_late_wire (.clk(clk), .reset(reset), .A(Shift_13_Y), .Y(Or_7_B_late));
    Junction_Or the_Or_7 (.A(Shift_12_Y), .B(Or_7_B_late), .Y(Or_7_Y));
    Junction_Lamp the_3 (.A(Shift_11_Y), .Y(_3_Y), .light(light_3));
endmodule

module Junction_late #(parameter LATE = 0, BITS = 0, START = 0) (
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

module Junction_NotAllEqual (
    input  wire A,
    input  wire B,
    input  wire C,
    output wire Y
);
    assign Y = (A ^ B) | (B ^ C);
endmodule

module Junction_Nimply (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & ~B;
endmodule

module Junction_Shift #(parameter BITS = 0, START = 0) (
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

module Junction_Or (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A | B;
endmodule

module Junction_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule
