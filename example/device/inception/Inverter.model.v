// Inverter from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.
// The signals that are on the wires at the start take 5 ticks. The ones of the inputs come after them.

module Inverter (
    input  wire clk,
    input  wire reset,
    output wire light_1_Lamp,
    output wire light_2_Lamp,
    output wire light_3_Lamp,
    output wire light_4_Lamp,
    output wire light_5_Lamp,
    output wire light_6_Lamp,
    output wire light_7_Lamp,
    output wire light_8_Lamp,
    output wire light_9_Lamp,
    output wire light_10_Lamp,
    output wire light_11_Lamp,
    output wire light_12_Lamp,
    output wire light_13_Lamp,
    output wire light_14_Lamp,
    output wire light_A_Lamp,
    output wire light_Y_Lamp
);
    wire _1_Or_Y;
    wire _1_Nimply_Y;
    wire _1_Shift_Y;
    wire _1_Shift_2_Y;
    wire _1_Or_2_Y;
    wire _1_Lamp_Y;
    wire _2_Or_Y;
    wire _2_Nimply_Y;
    wire _2_Shift_Y;
    wire _2_Shift_2_Y;
    wire _2_Or_2_Y;
    wire _2_Lamp_Y;
    wire _3_Or_Y;
    wire _3_Nimply_Y;
    wire _3_Shift_Y;
    wire _3_Shift_2_Y;
    wire _3_Or_2_Y;
    wire _3_Lamp_Y;
    wire _4_NotAllEqual_Y;
    wire _4_Nimply_Y;
    wire _4_Shift_Y;
    wire _4_Shift_2_Y;
    wire _4_Or_Y;
    wire _4_Lamp_Y;
    wire _4_Shift_3_Y;
    wire _5_NotAllEqual_Y;
    wire _5_Nimply_Y;
    wire _5_Shift_Y;
    wire _5_Shift_2_Y;
    wire _5_Or_Y;
    wire _5_Lamp_Y;
    wire _5_Shift_3_Y;
    wire _6_Or_Y;
    wire _6_Nimply_Y;
    wire _6_Shift_Y;
    wire _6_Shift_2_Y;
    wire _6_Or_2_Y;
    wire _6_Lamp_Y;
    wire _7_Or_Y;
    wire _7_Nimply_Y;
    wire _7_Shift_Y;
    wire _7_Shift_2_Y;
    wire _7_Or_2_Y;
    wire _7_Lamp_Y;
    wire _8_Or_Y;
    wire _8_Nimply_Y;
    wire _8_Shift_Y;
    wire _8_Shift_2_Y;
    wire _8_Or_2_Y;
    wire _8_Lamp_Y;
    wire _9_Xor_Y;
    wire _9_Nimply_Y;
    wire _9_Shift_Y;
    wire _9_Shift_2_Y;
    wire _9_Or_Y;
    wire _9_Lamp_Y;
    wire _9_Shift_3_Y;
    wire _9_Or_2_Y;
    wire _10_Or_Y;
    wire _10_Nimply_Y;
    wire _10_Shift_Y;
    wire _10_Shift_2_Y;
    wire _10_Or_2_Y;
    wire _10_Lamp_Y;
    wire _11_Or_Y;
    wire _11_Nimply_Y;
    wire _11_Shift_Y;
    wire _11_Shift_2_Y;
    wire _11_Or_2_Y;
    wire _11_Lamp_Y;
    wire _12_Or_Y;
    wire _12_Nimply_Y;
    wire _12_Shift_Y;
    wire _12_Shift_2_Y;
    wire _12_Or_2_Y;
    wire _12_Lamp_Y;
    wire _13_Or_Y;
    wire _13_Nimply_Y;
    wire _13_Shift_Y;
    wire _13_Shift_2_Y;
    wire _13_Or_2_Y;
    wire _13_Lamp_Y;
    wire _14_Xor_Y;
    wire _14_Nimply_Y;
    wire _14_Shift_Y;
    wire _14_Shift_2_Y;
    wire _14_Or_Y;
    wire _14_Lamp_Y;
    wire _14_Shift_3_Y;
    wire _14_Or_2_Y;
    wire A_Or_Y;
    wire A_Nimply_Y;
    wire A_Shift_Y;
    wire A_Shift_2_Y;
    wire A_Or_2_Y;
    wire A_Lamp_Y;
    wire Y_Or_Y;
    wire Y_Nimply_Y;
    wire Y_Shift_Y;
    wire Y_Shift_2_Y;
    wire Y_Or_2_Y;
    wire Y_Lamp_Y;
    wire Shift_Y;
    wire Shift_2_Y;
    wire Shift_3_Y;
    wire Shift_4_Y;
    wire Shift_5_Y;
    wire Shift_6_Y;
    wire Shift_7_Y;
    wire Shift_8_Y;
    wire Shift_9_Y;
    wire Shift_10_Y;
    wire Shift_11_Y;
    wire Shift_12_Y;
    wire Shift_13_Y;
    wire Shift_14_Y;
    wire Shift_15_Y;
    wire Shift_16_Y;
    wire Shift_17_Y;
    wire Shift_18_Y;
    wire Shift_19_Y;
    wire Shift_20_Y;
    wire Shift_21_Y;
    wire Shift_22_Y;
    wire Shift_23_Y;
    wire Shift_24_Y;
    wire Shift_25_Y;
    wire Shift_26_Y;
    wire Shift_27_Y;
    wire Shift_28_Y;
    wire Shift_29_Y;
    wire Shift_30_Y;
    wire Shift_31_Y;
    wire Shift_32_Y;
    wire Shift_33_Y;
    wire Shift_34_Y;
    wire BitSequence_Q;
    wire _1_Or_A_late;
    wire _1_Or_B_late;
    wire _1_Shift_2_A_late;
    wire _1_Shift_2_Y_raw;
    wire _1_Or_2_A_late;
    wire _1_Or_2_B_late;
    wire _2_Or_A_late;
    wire _2_Or_B_late;
    wire _2_Shift_2_A_late;
    wire _2_Shift_2_Y_raw;
    wire _2_Or_2_A_late;
    wire _2_Or_2_B_late;
    wire _3_Or_A_late;
    wire _3_Or_B_late;
    wire _3_Shift_2_A_late;
    wire _3_Shift_2_Y_raw;
    wire _3_Or_2_A_late;
    wire _3_Or_2_B_late;
    wire _4_Cross_B_late;
    wire _4_NotAllEqual_B_late;
    wire _4_NotAllEqual_C_late;
    wire _4_Nimply_A_late;
    wire _4_Shift_2_A_late;
    wire _4_Shift_2_Y_raw;
    wire _4_Or_A_late;
    wire _4_Or_B_late;
    wire _5_Cross_B_late;
    wire _5_NotAllEqual_B_late;
    wire _5_NotAllEqual_C_late;
    wire _5_Shift_2_A_late;
    wire _5_Shift_2_Y_raw;
    wire _5_Or_A_late;
    wire _5_Or_B_late;
    wire _6_Or_A_late;
    wire _6_Or_B_late;
    wire _6_Shift_2_A_late;
    wire _6_Shift_2_Y_raw;
    wire _6_Or_2_A_late;
    wire _6_Or_2_B_late;
    wire _7_Or_A_late;
    wire _7_Or_B_late;
    wire _7_Shift_2_A_late;
    wire _7_Shift_2_Y_raw;
    wire _7_Or_2_A_late;
    wire _7_Or_2_B_late;
    wire _8_Or_A_late;
    wire _8_Or_B_late;
    wire _8_Shift_2_A_late;
    wire _8_Shift_2_Y_raw;
    wire _8_Or_2_A_late;
    wire _8_Or_2_B_late;
    wire _9_Cross_B_late;
    wire _9_Shift_2_A_late;
    wire _9_Shift_2_Y_raw;
    wire _9_Or_A_late;
    wire _9_Or_B_late;
    wire _9_Or_2_A_late;
    wire _9_Or_2_B_late;
    wire _10_Or_A_late;
    wire _10_Or_B_late;
    wire _10_Shift_2_A_late;
    wire _10_Shift_2_Y_raw;
    wire _10_Or_2_A_late;
    wire _10_Or_2_B_late;
    wire _11_Or_A_late;
    wire _11_Or_B_late;
    wire _11_Shift_2_A_late;
    wire _11_Shift_2_Y_raw;
    wire _11_Or_2_A_late;
    wire _11_Or_2_B_late;
    wire _12_Or_A_late;
    wire _12_Or_B_late;
    wire _12_Shift_2_A_late;
    wire _12_Shift_2_Y_raw;
    wire _12_Or_2_A_late;
    wire _12_Or_2_B_late;
    wire _13_Or_A_late;
    wire _13_Or_B_late;
    wire _13_Shift_2_A_late;
    wire _13_Shift_2_Y_raw;
    wire _13_Or_2_A_late;
    wire _13_Or_2_B_late;
    wire _14_Cross_B_late;
    wire _14_Shift_2_A_late;
    wire _14_Shift_2_Y_raw;
    wire _14_Or_A_late;
    wire _14_Or_B_late;
    wire _14_Or_2_A_late;
    wire _14_Or_2_B_late;
    wire A_Or_A_late;
    wire A_Shift_2_A_late;
    wire A_Or_2_A_late;
    wire A_Or_2_B_late;
    wire Y_Or_B_late;
    wire Y_Shift_2_A_late;
    wire Y_Shift_2_Y_raw;
    wire Y_Or_2_A_late;
    wire Y_Or_2_B_late;
    wire _5_Cross_A_late;
    wire Shift_12_Y_raw;
    wire _4_Cross_A_late;
    wire _9_Cross_A_late;
    wire Shift_18_Y_raw;
    wire _14_Cross_A_late;
    wire BitSequence_Q_raw;
    // How many ticks have gone by, as not everything works from the first one on.
    reg [2:0] age;
    always @(posedge clk) age <= reset ? 3'd0 : age + (age != 3'd5);

    Inverter_late #(.LATE(13), .BITS(13), .START(13'b0000000000000)) _1_Or_A_late_wire (.clk(clk), .reset(reset), .A(Shift_3_Y), .Y(_1_Or_A_late));
    Inverter_late #(.LATE(11), .BITS(11), .START(11'b00000000000)) _1_Or_B_late_wire (.clk(clk), .reset(reset), .A(Shift_2_Y), .Y(_1_Or_B_late));
    Inverter_Or the_1_Or (.A(_1_Or_A_late), .B(_1_Or_B_late), .Y(_1_Or_Y));
    Inverter_Nimply the_1_Nimply (.A(_1_Or_Y), .B(_1_Or_2_Y), .Y(_1_Nimply_Y));
    Inverter_Shift #(.BITS(10), .START(10'b0000000000)) the_1_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(_1_Nimply_Y), .Y(_1_Shift_Y));
    Inverter_late #(.LATE(18), .BITS(18), .START(18'b000000000000000000)) _1_Shift_2_A_late_wire (.clk(clk), .reset(reset), .A(_1_Shift_Y), .Y(_1_Shift_2_A_late));
    assign _1_Shift_2_Y = _1_Shift_2_Y_raw && age >= 5;
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_1_Shift_2 (.clk(clk), .reset(reset), .tick(age >= 5), .A(_1_Shift_2_A_late), .Y(_1_Shift_2_Y_raw));
    Inverter_late #(.LATE(3), .BITS(3), .START(3'b000)) _1_Or_2_A_late_wire (.clk(clk), .reset(reset), .A(_1_Shift_2_Y), .Y(_1_Or_2_A_late));
    Inverter_late #(.LATE(7), .BITS(7), .START(7'b0000000)) _1_Or_2_B_late_wire (.clk(clk), .reset(reset), .A(_1_Shift_Y), .Y(_1_Or_2_B_late));
    Inverter_Or the_1_Or_2 (.A(_1_Or_2_A_late), .B(_1_Or_2_B_late), .Y(_1_Or_2_Y));
    Inverter_Lamp the_1_Lamp (.A(_1_Nimply_Y), .Y(_1_Lamp_Y), .light(light_1_Lamp));
    Inverter_late #(.LATE(15), .BITS(15), .START(15'b000000000000000)) _2_Or_A_late_wire (.clk(clk), .reset(reset), .A(Shift_4_Y), .Y(_2_Or_A_late));
    Inverter_late #(.LATE(15), .BITS(15), .START(15'b000000000000000)) _2_Or_B_late_wire (.clk(clk), .reset(reset), .A(Shift_5_Y), .Y(_2_Or_B_late));
    Inverter_Or the_2_Or (.A(_2_Or_A_late), .B(_2_Or_B_late), .Y(_2_Or_Y));
    Inverter_Nimply the_2_Nimply (.A(_2_Or_Y), .B(_2_Or_2_Y), .Y(_2_Nimply_Y));
    Inverter_Shift #(.BITS(10), .START(10'b0000000000)) the_2_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(_2_Nimply_Y), .Y(_2_Shift_Y));
    Inverter_late #(.LATE(18), .BITS(18), .START(18'b000000000000000000)) _2_Shift_2_A_late_wire (.clk(clk), .reset(reset), .A(_2_Shift_Y), .Y(_2_Shift_2_A_late));
    assign _2_Shift_2_Y = _2_Shift_2_Y_raw && age >= 5;
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_2_Shift_2 (.clk(clk), .reset(reset), .tick(age >= 5), .A(_2_Shift_2_A_late), .Y(_2_Shift_2_Y_raw));
    Inverter_late #(.LATE(3), .BITS(3), .START(3'b000)) _2_Or_2_A_late_wire (.clk(clk), .reset(reset), .A(_2_Shift_2_Y), .Y(_2_Or_2_A_late));
    Inverter_late #(.LATE(7), .BITS(7), .START(7'b0000000)) _2_Or_2_B_late_wire (.clk(clk), .reset(reset), .A(_2_Shift_Y), .Y(_2_Or_2_B_late));
    Inverter_Or the_2_Or_2 (.A(_2_Or_2_A_late), .B(_2_Or_2_B_late), .Y(_2_Or_2_Y));
    Inverter_Lamp the_2_Lamp (.A(_2_Nimply_Y), .Y(_2_Lamp_Y), .light(light_2_Lamp));
    Inverter_late #(.LATE(13), .BITS(13), .START(13'b0000000000000)) _3_Or_A_late_wire (.clk(clk), .reset(reset), .A(Shift_7_Y), .Y(_3_Or_A_late));
    Inverter_late #(.LATE(15), .BITS(15), .START(15'b000000000000000)) _3_Or_B_late_wire (.clk(clk), .reset(reset), .A(Shift_6_Y), .Y(_3_Or_B_late));
    Inverter_Or the_3_Or (.A(_3_Or_A_late), .B(_3_Or_B_late), .Y(_3_Or_Y));
    Inverter_Nimply the_3_Nimply (.A(_3_Or_Y), .B(_3_Or_2_Y), .Y(_3_Nimply_Y));
    Inverter_Shift #(.BITS(10), .START(10'b0000000000)) the_3_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(_3_Nimply_Y), .Y(_3_Shift_Y));
    Inverter_late #(.LATE(18), .BITS(18), .START(18'b000000010000000000)) _3_Shift_2_A_late_wire (.clk(clk), .reset(reset), .A(_3_Shift_Y), .Y(_3_Shift_2_A_late));
    assign _3_Shift_2_Y = _3_Shift_2_Y_raw && age >= 5;
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_3_Shift_2 (.clk(clk), .reset(reset), .tick(age >= 5), .A(_3_Shift_2_A_late), .Y(_3_Shift_2_Y_raw));
    Inverter_late #(.LATE(3), .BITS(3), .START(3'b000)) _3_Or_2_A_late_wire (.clk(clk), .reset(reset), .A(_3_Shift_2_Y), .Y(_3_Or_2_A_late));
    Inverter_late #(.LATE(7), .BITS(7), .START(7'b0000000)) _3_Or_2_B_late_wire (.clk(clk), .reset(reset), .A(_3_Shift_Y), .Y(_3_Or_2_B_late));
    Inverter_Or the_3_Or_2 (.A(_3_Or_2_A_late), .B(_3_Or_2_B_late), .Y(_3_Or_2_Y));
    Inverter_Lamp the_3_Lamp (.A(_3_Nimply_Y), .Y(_3_Lamp_Y), .light(light_3_Lamp));
    Inverter_late #(.LATE(16), .BITS(16), .START(16'b0000000000000000)) _4_Cross_B_late_wire (.clk(clk), .reset(reset), .A(Shift_8_Y), .Y(_4_Cross_B_late));
    Inverter_late #(.LATE(15), .BITS(15), .START(15'b000000000000000)) _4_NotAllEqual_B_late_wire (.clk(clk), .reset(reset), .A(Shift_14_Y), .Y(_4_NotAllEqual_B_late));
    Inverter_late #(.LATE(16), .BITS(16), .START(16'b0000000000000000)) _4_NotAllEqual_C_late_wire (.clk(clk), .reset(reset), .A(Shift_9_Y), .Y(_4_NotAllEqual_C_late));
    Inverter_NotAllEqual the_4_NotAllEqual (.A(_4_Cross_B_late), .B(_4_NotAllEqual_B_late), .C(_4_NotAllEqual_C_late), .Y(_4_NotAllEqual_Y));
    Inverter_late #(.LATE(0), .BITS(1), .START(1'b1)) _4_Nimply_A_late_wire (.clk(clk), .reset(reset), .A(_4_NotAllEqual_Y), .Y(_4_Nimply_A_late));
    Inverter_Nimply the_4_Nimply (.A(_4_Nimply_A_late), .B(_4_Or_Y), .Y(_4_Nimply_Y));
    Inverter_Shift #(.BITS(9), .START(9'b000000000)) the_4_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(_4_Nimply_Y), .Y(_4_Shift_Y));
    Inverter_late #(.LATE(16), .BITS(16), .START(16'b0000000000000000)) _4_Shift_2_A_late_wire (.clk(clk), .reset(reset), .A(_4_Shift_Y), .Y(_4_Shift_2_A_late));
    assign _4_Shift_2_Y = _4_Shift_2_Y_raw && age >= 5;
    Inverter_Shift #(.BITS(4), .START(4'b0000)) the_4_Shift_2 (.clk(clk), .reset(reset), .tick(age >= 5), .A(_4_Shift_2_A_late), .Y(_4_Shift_2_Y_raw));
    Inverter_late #(.LATE(5), .BITS(5), .START(5'b00000)) _4_Or_A_late_wire (.clk(clk), .reset(reset), .A(_4_Shift_2_Y), .Y(_4_Or_A_late));
    Inverter_late #(.LATE(8), .BITS(8), .START(8'b00000000)) _4_Or_B_late_wire (.clk(clk), .reset(reset), .A(_4_Shift_Y), .Y(_4_Or_B_late));
    Inverter_Or the_4_Or (.A(_4_Or_A_late), .B(_4_Or_B_late), .Y(_4_Or_Y));
    Inverter_Lamp the_4_Lamp (.A(_4_Nimply_Y), .Y(_4_Lamp_Y), .light(light_4_Lamp));
    Inverter_Shift #(.BITS(1), .START(1'b0)) the_4_Shift_3 (.clk(clk), .reset(reset), .tick(1'b1), .A(_4_Nimply_Y), .Y(_4_Shift_3_Y));
    Inverter_late #(.LATE(16), .BITS(16), .START(16'b0000000000000000)) _5_Cross_B_late_wire (.clk(clk), .reset(reset), .A(Shift_20_Y), .Y(_5_Cross_B_late));
    Inverter_late #(.LATE(14), .BITS(14), .START(14'b00000000000000)) _5_NotAllEqual_B_late_wire (.clk(clk), .reset(reset), .A(Shift_11_Y), .Y(_5_NotAllEqual_B_late));
    Inverter_late #(.LATE(16), .BITS(16), .START(16'b0000000000000000)) _5_NotAllEqual_C_late_wire (.clk(clk), .reset(reset), .A(Shift_10_Y), .Y(_5_NotAllEqual_C_late));
    Inverter_NotAllEqual the_5_NotAllEqual (.A(_5_Cross_B_late), .B(_5_NotAllEqual_B_late), .C(_5_NotAllEqual_C_late), .Y(_5_NotAllEqual_Y));
    Inverter_Nimply the_5_Nimply (.A(_5_NotAllEqual_Y), .B(_5_Or_Y), .Y(_5_Nimply_Y));
    Inverter_Shift #(.BITS(9), .START(9'b000000000)) the_5_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(_5_Nimply_Y), .Y(_5_Shift_Y));
    Inverter_late #(.LATE(16), .BITS(16), .START(16'b0000000000000000)) _5_Shift_2_A_late_wire (.clk(clk), .reset(reset), .A(_5_Shift_Y), .Y(_5_Shift_2_A_late));
    assign _5_Shift_2_Y = _5_Shift_2_Y_raw && age >= 5;
    Inverter_Shift #(.BITS(4), .START(4'b0000)) the_5_Shift_2 (.clk(clk), .reset(reset), .tick(age >= 5), .A(_5_Shift_2_A_late), .Y(_5_Shift_2_Y_raw));
    Inverter_late #(.LATE(5), .BITS(5), .START(5'b00000)) _5_Or_A_late_wire (.clk(clk), .reset(reset), .A(_5_Shift_2_Y), .Y(_5_Or_A_late));
    Inverter_late #(.LATE(8), .BITS(8), .START(8'b00000000)) _5_Or_B_late_wire (.clk(clk), .reset(reset), .A(_5_Shift_Y), .Y(_5_Or_B_late));
    Inverter_Or the_5_Or (.A(_5_Or_A_late), .B(_5_Or_B_late), .Y(_5_Or_Y));
    Inverter_Lamp the_5_Lamp (.A(_5_Nimply_Y), .Y(_5_Lamp_Y), .light(light_5_Lamp));
    Inverter_Shift #(.BITS(1), .START(1'b0)) the_5_Shift_3 (.clk(clk), .reset(reset), .tick(1'b1), .A(_5_Nimply_Y), .Y(_5_Shift_3_Y));
    Inverter_late #(.LATE(18), .BITS(18), .START(18'b000000000000000000)) _6_Or_A_late_wire (.clk(clk), .reset(reset), .A(Shift_Y), .Y(_6_Or_A_late));
    Inverter_late #(.LATE(6), .BITS(6), .START(6'b000000)) _6_Or_B_late_wire (.clk(clk), .reset(reset), .A(Shift_12_Y), .Y(_6_Or_B_late));
    Inverter_Or the_6_Or (.A(_6_Or_A_late), .B(_6_Or_B_late), .Y(_6_Or_Y));
    Inverter_Nimply the_6_Nimply (.A(_6_Or_Y), .B(_6_Or_2_Y), .Y(_6_Nimply_Y));
    Inverter_Shift #(.BITS(10), .START(10'b0000000000)) the_6_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(_6_Nimply_Y), .Y(_6_Shift_Y));
    Inverter_late #(.LATE(18), .BITS(18), .START(18'b000000000000000000)) _6_Shift_2_A_late_wire (.clk(clk), .reset(reset), .A(_6_Shift_Y), .Y(_6_Shift_2_A_late));
    assign _6_Shift_2_Y = _6_Shift_2_Y_raw && age >= 5;
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_6_Shift_2 (.clk(clk), .reset(reset), .tick(age >= 5), .A(_6_Shift_2_A_late), .Y(_6_Shift_2_Y_raw));
    Inverter_late #(.LATE(3), .BITS(3), .START(3'b000)) _6_Or_2_A_late_wire (.clk(clk), .reset(reset), .A(_6_Shift_2_Y), .Y(_6_Or_2_A_late));
    Inverter_late #(.LATE(7), .BITS(7), .START(7'b0000000)) _6_Or_2_B_late_wire (.clk(clk), .reset(reset), .A(_6_Shift_Y), .Y(_6_Or_2_B_late));
    Inverter_Or the_6_Or_2 (.A(_6_Or_2_A_late), .B(_6_Or_2_B_late), .Y(_6_Or_2_Y));
    Inverter_Lamp the_6_Lamp (.A(_6_Nimply_Y), .Y(_6_Lamp_Y), .light(light_6_Lamp));
    Inverter_late #(.LATE(15), .BITS(15), .START(15'b000000000000000)) _7_Or_A_late_wire (.clk(clk), .reset(reset), .A(Shift_16_Y), .Y(_7_Or_A_late));
    Inverter_late #(.LATE(6), .BITS(6), .START(6'b000000)) _7_Or_B_late_wire (.clk(clk), .reset(reset), .A(Shift_13_Y), .Y(_7_Or_B_late));
    Inverter_Or the_7_Or (.A(_7_Or_A_late), .B(_7_Or_B_late), .Y(_7_Or_Y));
    Inverter_Nimply the_7_Nimply (.A(_7_Or_Y), .B(_7_Or_2_Y), .Y(_7_Nimply_Y));
    Inverter_Shift #(.BITS(10), .START(10'b0000000000)) the_7_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(_7_Nimply_Y), .Y(_7_Shift_Y));
    Inverter_late #(.LATE(18), .BITS(18), .START(18'b000000000000000000)) _7_Shift_2_A_late_wire (.clk(clk), .reset(reset), .A(_7_Shift_Y), .Y(_7_Shift_2_A_late));
    assign _7_Shift_2_Y = _7_Shift_2_Y_raw && age >= 5;
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_7_Shift_2 (.clk(clk), .reset(reset), .tick(age >= 5), .A(_7_Shift_2_A_late), .Y(_7_Shift_2_Y_raw));
    Inverter_late #(.LATE(3), .BITS(3), .START(3'b000)) _7_Or_2_A_late_wire (.clk(clk), .reset(reset), .A(_7_Shift_2_Y), .Y(_7_Or_2_A_late));
    Inverter_late #(.LATE(7), .BITS(7), .START(7'b0000000)) _7_Or_2_B_late_wire (.clk(clk), .reset(reset), .A(_7_Shift_Y), .Y(_7_Or_2_B_late));
    Inverter_Or the_7_Or_2 (.A(_7_Or_2_A_late), .B(_7_Or_2_B_late), .Y(_7_Or_2_Y));
    Inverter_Lamp the_7_Lamp (.A(_7_Nimply_Y), .Y(_7_Lamp_Y), .light(light_7_Lamp));
    Inverter_late #(.LATE(6), .BITS(6), .START(6'b000000)) _8_Or_A_late_wire (.clk(clk), .reset(reset), .A(Shift_18_Y), .Y(_8_Or_A_late));
    Inverter_late #(.LATE(12), .BITS(12), .START(12'b000000000000)) _8_Or_B_late_wire (.clk(clk), .reset(reset), .A(Shift_15_Y), .Y(_8_Or_B_late));
    Inverter_Or the_8_Or (.A(_8_Or_A_late), .B(_8_Or_B_late), .Y(_8_Or_Y));
    Inverter_Nimply the_8_Nimply (.A(_8_Or_Y), .B(_8_Or_2_Y), .Y(_8_Nimply_Y));
    Inverter_Shift #(.BITS(10), .START(10'b0000000000)) the_8_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(_8_Nimply_Y), .Y(_8_Shift_Y));
    Inverter_late #(.LATE(18), .BITS(18), .START(18'b000000000000000000)) _8_Shift_2_A_late_wire (.clk(clk), .reset(reset), .A(_8_Shift_Y), .Y(_8_Shift_2_A_late));
    assign _8_Shift_2_Y = _8_Shift_2_Y_raw && age >= 5;
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_8_Shift_2 (.clk(clk), .reset(reset), .tick(age >= 5), .A(_8_Shift_2_A_late), .Y(_8_Shift_2_Y_raw));
    Inverter_late #(.LATE(3), .BITS(3), .START(3'b000)) _8_Or_2_A_late_wire (.clk(clk), .reset(reset), .A(_8_Shift_2_Y), .Y(_8_Or_2_A_late));
    Inverter_late #(.LATE(7), .BITS(7), .START(7'b0000000)) _8_Or_2_B_late_wire (.clk(clk), .reset(reset), .A(_8_Shift_Y), .Y(_8_Or_2_B_late));
    Inverter_Or the_8_Or_2 (.A(_8_Or_2_A_late), .B(_8_Or_2_B_late), .Y(_8_Or_2_Y));
    Inverter_Lamp the_8_Lamp (.A(_8_Nimply_Y), .Y(_8_Lamp_Y), .light(light_8_Lamp));
    Inverter_late #(.LATE(15), .BITS(15), .START(15'b000000000000000)) _9_Cross_B_late_wire (.clk(clk), .reset(reset), .A(Shift_31_Y), .Y(_9_Cross_B_late));
    Inverter_Xor the_9_Xor (.A(_9_Cross_B_late), .B(_9_Or_2_Y), .Y(_9_Xor_Y));
    Inverter_Nimply the_9_Nimply (.A(_9_Xor_Y), .B(_9_Or_Y), .Y(_9_Nimply_Y));
    Inverter_Shift #(.BITS(9), .START(9'b000000000)) the_9_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(_9_Nimply_Y), .Y(_9_Shift_Y));
    Inverter_late #(.LATE(17), .BITS(17), .START(17'b00000000000000000)) _9_Shift_2_A_late_wire (.clk(clk), .reset(reset), .A(_9_Shift_Y), .Y(_9_Shift_2_A_late));
    assign _9_Shift_2_Y = _9_Shift_2_Y_raw && age >= 5;
    Inverter_Shift #(.BITS(4), .START(4'b0000)) the_9_Shift_2 (.clk(clk), .reset(reset), .tick(age >= 5), .A(_9_Shift_2_A_late), .Y(_9_Shift_2_Y_raw));
    Inverter_late #(.LATE(4), .BITS(4), .START(4'b0000)) _9_Or_A_late_wire (.clk(clk), .reset(reset), .A(_9_Shift_2_Y), .Y(_9_Or_A_late));
    Inverter_late #(.LATE(8), .BITS(8), .START(8'b00000000)) _9_Or_B_late_wire (.clk(clk), .reset(reset), .A(_9_Shift_Y), .Y(_9_Or_B_late));
    Inverter_Or the_9_Or (.A(_9_Or_A_late), .B(_9_Or_B_late), .Y(_9_Or_Y));
    Inverter_Lamp the_9_Lamp (.A(_9_Nimply_Y), .Y(_9_Lamp_Y), .light(light_9_Lamp));
    Inverter_Shift #(.BITS(1), .START(1'b0)) the_9_Shift_3 (.clk(clk), .reset(reset), .tick(1'b1), .A(_9_Nimply_Y), .Y(_9_Shift_3_Y));
    Inverter_late #(.LATE(12), .BITS(12), .START(12'b000000000000)) _9_Or_2_A_late_wire (.clk(clk), .reset(reset), .A(Shift_17_Y), .Y(_9_Or_2_A_late));
    Inverter_late #(.LATE(14), .BITS(14), .START(14'b00000000000000)) _9_Or_2_B_late_wire (.clk(clk), .reset(reset), .A(Shift_34_Y), .Y(_9_Or_2_B_late));
    Inverter_Or the_9_Or_2 (.A(_9_Or_2_A_late), .B(_9_Or_2_B_late), .Y(_9_Or_2_Y));
    Inverter_late #(.LATE(16), .BITS(16), .START(16'b0000000000000000)) _10_Or_A_late_wire (.clk(clk), .reset(reset), .A(Shift_29_Y), .Y(_10_Or_A_late));
    Inverter_late #(.LATE(16), .BITS(16), .START(16'b0000000000000000)) _10_Or_B_late_wire (.clk(clk), .reset(reset), .A(Shift_32_Y), .Y(_10_Or_B_late));
    Inverter_Or the_10_Or (.A(_10_Or_A_late), .B(_10_Or_B_late), .Y(_10_Or_Y));
    Inverter_Nimply the_10_Nimply (.A(_10_Or_Y), .B(_10_Or_2_Y), .Y(_10_Nimply_Y));
    Inverter_Shift #(.BITS(10), .START(10'b0000000000)) the_10_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(_10_Nimply_Y), .Y(_10_Shift_Y));
    Inverter_late #(.LATE(18), .BITS(18), .START(18'b000000000000000000)) _10_Shift_2_A_late_wire (.clk(clk), .reset(reset), .A(_10_Shift_Y), .Y(_10_Shift_2_A_late));
    assign _10_Shift_2_Y = _10_Shift_2_Y_raw && age >= 5;
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_10_Shift_2 (.clk(clk), .reset(reset), .tick(age >= 5), .A(_10_Shift_2_A_late), .Y(_10_Shift_2_Y_raw));
    Inverter_late #(.LATE(3), .BITS(3), .START(3'b000)) _10_Or_2_A_late_wire (.clk(clk), .reset(reset), .A(_10_Shift_2_Y), .Y(_10_Or_2_A_late));
    Inverter_late #(.LATE(7), .BITS(7), .START(7'b0000000)) _10_Or_2_B_late_wire (.clk(clk), .reset(reset), .A(_10_Shift_Y), .Y(_10_Or_2_B_late));
    Inverter_Or the_10_Or_2 (.A(_10_Or_2_A_late), .B(_10_Or_2_B_late), .Y(_10_Or_2_Y));
    Inverter_Lamp the_10_Lamp (.A(_10_Nimply_Y), .Y(_10_Lamp_Y), .light(light_10_Lamp));
    Inverter_late #(.LATE(12), .BITS(12), .START(12'b000000000000)) _11_Or_A_late_wire (.clk(clk), .reset(reset), .A(Shift_19_Y), .Y(_11_Or_A_late));
    Inverter_late #(.LATE(14), .BITS(14), .START(14'b00000000000000)) _11_Or_B_late_wire (.clk(clk), .reset(reset), .A(Shift_22_Y), .Y(_11_Or_B_late));
    Inverter_Or the_11_Or (.A(_11_Or_A_late), .B(_11_Or_B_late), .Y(_11_Or_Y));
    Inverter_Nimply the_11_Nimply (.A(_11_Or_Y), .B(_11_Or_2_Y), .Y(_11_Nimply_Y));
    Inverter_Shift #(.BITS(10), .START(10'b0000000000)) the_11_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(_11_Nimply_Y), .Y(_11_Shift_Y));
    Inverter_late #(.LATE(18), .BITS(18), .START(18'b000000000000000000)) _11_Shift_2_A_late_wire (.clk(clk), .reset(reset), .A(_11_Shift_Y), .Y(_11_Shift_2_A_late));
    assign _11_Shift_2_Y = _11_Shift_2_Y_raw && age >= 5;
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_11_Shift_2 (.clk(clk), .reset(reset), .tick(age >= 5), .A(_11_Shift_2_A_late), .Y(_11_Shift_2_Y_raw));
    Inverter_late #(.LATE(3), .BITS(3), .START(3'b000)) _11_Or_2_A_late_wire (.clk(clk), .reset(reset), .A(_11_Shift_2_Y), .Y(_11_Or_2_A_late));
    Inverter_late #(.LATE(7), .BITS(7), .START(7'b0000000)) _11_Or_2_B_late_wire (.clk(clk), .reset(reset), .A(_11_Shift_Y), .Y(_11_Or_2_B_late));
    Inverter_Or the_11_Or_2 (.A(_11_Or_2_A_late), .B(_11_Or_2_B_late), .Y(_11_Or_2_Y));
    Inverter_Lamp the_11_Lamp (.A(_11_Nimply_Y), .Y(_11_Lamp_Y), .light(light_11_Lamp));
    Inverter_late #(.LATE(15), .BITS(15), .START(15'b000000000000000)) _12_Or_A_late_wire (.clk(clk), .reset(reset), .A(Shift_24_Y), .Y(_12_Or_A_late));
    Inverter_late #(.LATE(14), .BITS(14), .START(14'b00000000000000)) _12_Or_B_late_wire (.clk(clk), .reset(reset), .A(Shift_21_Y), .Y(_12_Or_B_late));
    Inverter_Or the_12_Or (.A(_12_Or_A_late), .B(_12_Or_B_late), .Y(_12_Or_Y));
    Inverter_Nimply the_12_Nimply (.A(_12_Or_Y), .B(_12_Or_2_Y), .Y(_12_Nimply_Y));
    Inverter_Shift #(.BITS(10), .START(10'b0000000000)) the_12_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(_12_Nimply_Y), .Y(_12_Shift_Y));
    Inverter_late #(.LATE(18), .BITS(18), .START(18'b000000000000000000)) _12_Shift_2_A_late_wire (.clk(clk), .reset(reset), .A(_12_Shift_Y), .Y(_12_Shift_2_A_late));
    assign _12_Shift_2_Y = _12_Shift_2_Y_raw && age >= 5;
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_12_Shift_2 (.clk(clk), .reset(reset), .tick(age >= 5), .A(_12_Shift_2_A_late), .Y(_12_Shift_2_Y_raw));
    Inverter_late #(.LATE(3), .BITS(3), .START(3'b000)) _12_Or_2_A_late_wire (.clk(clk), .reset(reset), .A(_12_Shift_2_Y), .Y(_12_Or_2_A_late));
    Inverter_late #(.LATE(7), .BITS(7), .START(7'b0000000)) _12_Or_2_B_late_wire (.clk(clk), .reset(reset), .A(_12_Shift_Y), .Y(_12_Or_2_B_late));
    Inverter_Or the_12_Or_2 (.A(_12_Or_2_A_late), .B(_12_Or_2_B_late), .Y(_12_Or_2_Y));
    Inverter_Lamp the_12_Lamp (.A(_12_Nimply_Y), .Y(_12_Lamp_Y), .light(light_12_Lamp));
    Inverter_late #(.LATE(6), .BITS(6), .START(6'b000000)) _13_Or_A_late_wire (.clk(clk), .reset(reset), .A(Shift_26_Y), .Y(_13_Or_A_late));
    Inverter_late #(.LATE(13), .BITS(13), .START(13'b0000000000000)) _13_Or_B_late_wire (.clk(clk), .reset(reset), .A(Shift_23_Y), .Y(_13_Or_B_late));
    Inverter_Or the_13_Or (.A(_13_Or_A_late), .B(_13_Or_B_late), .Y(_13_Or_Y));
    Inverter_Nimply the_13_Nimply (.A(_13_Or_Y), .B(_13_Or_2_Y), .Y(_13_Nimply_Y));
    Inverter_Shift #(.BITS(10), .START(10'b0000000000)) the_13_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(_13_Nimply_Y), .Y(_13_Shift_Y));
    Inverter_late #(.LATE(18), .BITS(18), .START(18'b000000000000000000)) _13_Shift_2_A_late_wire (.clk(clk), .reset(reset), .A(_13_Shift_Y), .Y(_13_Shift_2_A_late));
    assign _13_Shift_2_Y = _13_Shift_2_Y_raw && age >= 5;
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_13_Shift_2 (.clk(clk), .reset(reset), .tick(age >= 5), .A(_13_Shift_2_A_late), .Y(_13_Shift_2_Y_raw));
    Inverter_late #(.LATE(3), .BITS(3), .START(3'b000)) _13_Or_2_A_late_wire (.clk(clk), .reset(reset), .A(_13_Shift_2_Y), .Y(_13_Or_2_A_late));
    Inverter_late #(.LATE(7), .BITS(7), .START(7'b0000000)) _13_Or_2_B_late_wire (.clk(clk), .reset(reset), .A(_13_Shift_Y), .Y(_13_Or_2_B_late));
    Inverter_Or the_13_Or_2 (.A(_13_Or_2_A_late), .B(_13_Or_2_B_late), .Y(_13_Or_2_Y));
    Inverter_Lamp the_13_Lamp (.A(_13_Nimply_Y), .Y(_13_Lamp_Y), .light(light_13_Lamp));
    Inverter_late #(.LATE(12), .BITS(12), .START(12'b000000000000)) _14_Cross_B_late_wire (.clk(clk), .reset(reset), .A(Shift_30_Y), .Y(_14_Cross_B_late));
    Inverter_Xor the_14_Xor (.A(_14_Cross_B_late), .B(_14_Or_2_Y), .Y(_14_Xor_Y));
    Inverter_Nimply the_14_Nimply (.A(_14_Xor_Y), .B(_14_Or_Y), .Y(_14_Nimply_Y));
    Inverter_Shift #(.BITS(9), .START(9'b000000000)) the_14_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(_14_Nimply_Y), .Y(_14_Shift_Y));
    Inverter_late #(.LATE(17), .BITS(17), .START(17'b00000000000000000)) _14_Shift_2_A_late_wire (.clk(clk), .reset(reset), .A(_14_Shift_Y), .Y(_14_Shift_2_A_late));
    assign _14_Shift_2_Y = _14_Shift_2_Y_raw && age >= 5;
    Inverter_Shift #(.BITS(4), .START(4'b0000)) the_14_Shift_2 (.clk(clk), .reset(reset), .tick(age >= 5), .A(_14_Shift_2_A_late), .Y(_14_Shift_2_Y_raw));
    Inverter_late #(.LATE(4), .BITS(4), .START(4'b0000)) _14_Or_A_late_wire (.clk(clk), .reset(reset), .A(_14_Shift_2_Y), .Y(_14_Or_A_late));
    Inverter_late #(.LATE(8), .BITS(8), .START(8'b00000000)) _14_Or_B_late_wire (.clk(clk), .reset(reset), .A(_14_Shift_Y), .Y(_14_Or_B_late));
    Inverter_Or the_14_Or (.A(_14_Or_A_late), .B(_14_Or_B_late), .Y(_14_Or_Y));
    Inverter_Lamp the_14_Lamp (.A(_14_Nimply_Y), .Y(_14_Lamp_Y), .light(light_14_Lamp));
    Inverter_Shift #(.BITS(1), .START(1'b0)) the_14_Shift_3 (.clk(clk), .reset(reset), .tick(1'b1), .A(_14_Nimply_Y), .Y(_14_Shift_3_Y));
    Inverter_late #(.LATE(12), .BITS(12), .START(12'b000000000000)) _14_Or_2_A_late_wire (.clk(clk), .reset(reset), .A(Shift_25_Y), .Y(_14_Or_2_A_late));
    Inverter_late #(.LATE(22), .BITS(22), .START(22'b0000000000000000000000)) _14_Or_2_B_late_wire (.clk(clk), .reset(reset), .A(Shift_27_Y), .Y(_14_Or_2_B_late));
    Inverter_Or the_14_Or_2 (.A(_14_Or_2_A_late), .B(_14_Or_2_B_late), .Y(_14_Or_2_Y));
    Inverter_late #(.LATE(6), .BITS(6), .START(6'b000000)) A_Or_A_late_wire (.clk(clk), .reset(reset), .A(Shift_28_Y), .Y(A_Or_A_late));
    Inverter_Or the_A_Or (.A(A_Or_A_late), .B(BitSequence_Q), .Y(A_Or_Y));
    Inverter_Nimply the_A_Nimply (.A(A_Or_Y), .B(A_Or_2_Y), .Y(A_Nimply_Y));
    Inverter_Shift #(.BITS(10), .START(10'b0000000000)) the_A_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(A_Nimply_Y), .Y(A_Shift_Y));
    Inverter_late #(.LATE(18), .BITS(18), .START(18'b000000000000000000)) A_Shift_2_A_late_wire (.clk(clk), .reset(reset), .A(A_Shift_Y), .Y(A_Shift_2_A_late));
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_A_Shift_2 (.clk(clk), .reset(reset), .tick(1'b1), .A(A_Shift_2_A_late), .Y(A_Shift_2_Y));
    Inverter_late #(.LATE(3), .BITS(3), .START(3'b000)) A_Or_2_A_late_wire (.clk(clk), .reset(reset), .A(A_Shift_2_Y), .Y(A_Or_2_A_late));
    Inverter_late #(.LATE(7), .BITS(7), .START(7'b0000000)) A_Or_2_B_late_wire (.clk(clk), .reset(reset), .A(A_Shift_Y), .Y(A_Or_2_B_late));
    Inverter_Or the_A_Or_2 (.A(A_Or_2_A_late), .B(A_Or_2_B_late), .Y(A_Or_2_Y));
    Inverter_Lamp the_A_Lamp (.A(A_Nimply_Y), .Y(A_Lamp_Y), .light(light_A_Lamp));
    Inverter_late #(.LATE(16), .BITS(16), .START(16'b0000000000000000)) Y_Or_B_late_wire (.clk(clk), .reset(reset), .A(Shift_33_Y), .Y(Y_Or_B_late));
    Inverter_Or the_Y_Or (.A(1'b0), .B(Y_Or_B_late), .Y(Y_Or_Y));
    Inverter_Nimply the_Y_Nimply (.A(Y_Or_Y), .B(Y_Or_2_Y), .Y(Y_Nimply_Y));
    Inverter_Shift #(.BITS(10), .START(10'b0000000000)) the_Y_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(Y_Nimply_Y), .Y(Y_Shift_Y));
    Inverter_late #(.LATE(18), .BITS(18), .START(18'b000000000000000000)) Y_Shift_2_A_late_wire (.clk(clk), .reset(reset), .A(Y_Shift_Y), .Y(Y_Shift_2_A_late));
    assign Y_Shift_2_Y = Y_Shift_2_Y_raw && age >= 5;
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_Y_Shift_2 (.clk(clk), .reset(reset), .tick(age >= 5), .A(Y_Shift_2_A_late), .Y(Y_Shift_2_Y_raw));
    Inverter_late #(.LATE(3), .BITS(3), .START(3'b000)) Y_Or_2_A_late_wire (.clk(clk), .reset(reset), .A(Y_Shift_2_Y), .Y(Y_Or_2_A_late));
    Inverter_late #(.LATE(7), .BITS(7), .START(7'b0000000)) Y_Or_2_B_late_wire (.clk(clk), .reset(reset), .A(Y_Shift_Y), .Y(Y_Or_2_B_late));
    Inverter_Or the_Y_Or_2 (.A(Y_Or_2_A_late), .B(Y_Or_2_B_late), .Y(Y_Or_2_Y));
    Inverter_Lamp the_Y_Lamp (.A(Y_Nimply_Y), .Y(Y_Lamp_Y), .light(light_Y_Lamp));
    Inverter_Shift #(.BITS(2), .START(2'b00)) the_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(_1_Nimply_Y), .Y(Shift_Y));
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_Shift_2 (.clk(clk), .reset(reset), .tick(1'b1), .A(_6_Nimply_Y), .Y(Shift_2_Y));
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_Shift_3 (.clk(clk), .reset(reset), .tick(1'b1), .A(_2_Nimply_Y), .Y(Shift_3_Y));
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_Shift_4 (.clk(clk), .reset(reset), .tick(1'b1), .A(_1_Nimply_Y), .Y(Shift_4_Y));
    Inverter_Shift #(.BITS(2), .START(2'b00)) the_Shift_5 (.clk(clk), .reset(reset), .tick(1'b1), .A(_3_Nimply_Y), .Y(Shift_5_Y));
    Inverter_Shift #(.BITS(2), .START(2'b00)) the_Shift_6 (.clk(clk), .reset(reset), .tick(1'b1), .A(_2_Nimply_Y), .Y(Shift_6_Y));
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_Shift_7 (.clk(clk), .reset(reset), .tick(1'b1), .A(_4_Nimply_Y), .Y(Shift_7_Y));
    Inverter_Shift #(.BITS(2), .START(2'b00)) the_Shift_8 (.clk(clk), .reset(reset), .tick(1'b1), .A(_3_Nimply_Y), .Y(Shift_8_Y));
    Inverter_Shift #(.BITS(1), .START(1'b0)) the_Shift_9 (.clk(clk), .reset(reset), .tick(1'b1), .A(_5_Nimply_Y), .Y(Shift_9_Y));
    Inverter_Shift #(.BITS(1), .START(1'b0)) the_Shift_10 (.clk(clk), .reset(reset), .tick(1'b1), .A(_4_Nimply_Y), .Y(Shift_10_Y));
    Inverter_Shift #(.BITS(2), .START(2'b00)) the_Shift_11 (.clk(clk), .reset(reset), .tick(1'b1), .A(_6_Nimply_Y), .Y(Shift_11_Y));
    Inverter_late #(.LATE(9), .BITS(9), .START(9'b000000000)) _5_Cross_A_late_wire (.clk(clk), .reset(reset), .A(_5_Shift_3_Y), .Y(_5_Cross_A_late));
    assign Shift_12_Y = Shift_12_Y_raw && age >= 1;
    Inverter_Shift #(.BITS(2), .START(2'b00)) the_Shift_12 (.clk(clk), .reset(reset), .tick(age >= 1), .A(_5_Cross_A_late), .Y(Shift_12_Y_raw));
    Inverter_late #(.LATE(9), .BITS(9), .START(9'b000000000)) _4_Cross_A_late_wire (.clk(clk), .reset(reset), .A(_4_Shift_3_Y), .Y(_4_Cross_A_late));
    Inverter_Shift #(.BITS(2), .START(2'b00)) the_Shift_13 (.clk(clk), .reset(reset), .tick(1'b1), .A(_4_Cross_A_late), .Y(Shift_13_Y));
    Inverter_Shift #(.BITS(1), .START(1'b0)) the_Shift_14 (.clk(clk), .reset(reset), .tick(1'b1), .A(_7_Nimply_Y), .Y(Shift_14_Y));
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_Shift_15 (.clk(clk), .reset(reset), .tick(1'b1), .A(_7_Nimply_Y), .Y(Shift_15_Y));
    Inverter_Shift #(.BITS(4), .START(4'b0000)) the_Shift_16 (.clk(clk), .reset(reset), .tick(1'b1), .A(_8_Nimply_Y), .Y(Shift_16_Y));
    Inverter_Shift #(.BITS(2), .START(2'b00)) the_Shift_17 (.clk(clk), .reset(reset), .tick(1'b1), .A(_8_Nimply_Y), .Y(Shift_17_Y));
    Inverter_late #(.LATE(10), .BITS(10), .START(10'b0000000000)) _9_Cross_A_late_wire (.clk(clk), .reset(reset), .A(_9_Shift_3_Y), .Y(_9_Cross_A_late));
    assign Shift_18_Y = Shift_18_Y_raw && age >= 1;
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_Shift_18 (.clk(clk), .reset(reset), .tick(age >= 1), .A(_9_Cross_A_late), .Y(Shift_18_Y_raw));
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_Shift_19 (.clk(clk), .reset(reset), .tick(1'b1), .A(_5_Nimply_Y), .Y(Shift_19_Y));
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_Shift_20 (.clk(clk), .reset(reset), .tick(1'b1), .A(_11_Nimply_Y), .Y(Shift_20_Y));
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_Shift_21 (.clk(clk), .reset(reset), .tick(1'b1), .A(_11_Nimply_Y), .Y(Shift_21_Y));
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_Shift_22 (.clk(clk), .reset(reset), .tick(1'b1), .A(_12_Nimply_Y), .Y(Shift_22_Y));
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_Shift_23 (.clk(clk), .reset(reset), .tick(1'b1), .A(_12_Nimply_Y), .Y(Shift_23_Y));
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_Shift_24 (.clk(clk), .reset(reset), .tick(1'b1), .A(_13_Nimply_Y), .Y(Shift_24_Y));
    Inverter_Shift #(.BITS(2), .START(2'b00)) the_Shift_25 (.clk(clk), .reset(reset), .tick(1'b1), .A(_13_Nimply_Y), .Y(Shift_25_Y));
    Inverter_late #(.LATE(10), .BITS(10), .START(10'b0000000000)) _14_Cross_A_late_wire (.clk(clk), .reset(reset), .A(_14_Shift_3_Y), .Y(_14_Cross_A_late));
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_Shift_26 (.clk(clk), .reset(reset), .tick(1'b1), .A(_14_Cross_A_late), .Y(Shift_26_Y));
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_Shift_27 (.clk(clk), .reset(reset), .tick(1'b1), .A(A_Nimply_Y), .Y(Shift_27_Y));
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_Shift_28 (.clk(clk), .reset(reset), .tick(1'b1), .A(_14_Nimply_Y), .Y(Shift_28_Y));
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_Shift_29 (.clk(clk), .reset(reset), .tick(1'b1), .A(_14_Nimply_Y), .Y(Shift_29_Y));
    Inverter_Shift #(.BITS(3), .START(3'b000)) the_Shift_30 (.clk(clk), .reset(reset), .tick(1'b1), .A(_10_Nimply_Y), .Y(Shift_30_Y));
    Inverter_Shift #(.BITS(2), .START(2'b00)) the_Shift_31 (.clk(clk), .reset(reset), .tick(1'b1), .A(_10_Nimply_Y), .Y(Shift_31_Y));
    Inverter_Shift #(.BITS(1), .START(1'b0)) the_Shift_32 (.clk(clk), .reset(reset), .tick(1'b1), .A(_9_Nimply_Y), .Y(Shift_32_Y));
    Inverter_Shift #(.BITS(2), .START(2'b00)) the_Shift_33 (.clk(clk), .reset(reset), .tick(1'b1), .A(_9_Nimply_Y), .Y(Shift_33_Y));
    Inverter_Shift #(.BITS(2), .START(2'b00)) the_Shift_34 (.clk(clk), .reset(reset), .tick(1'b1), .A(Y_Nimply_Y), .Y(Shift_34_Y));
    assign BitSequence_Q = BitSequence_Q_raw && age >= 5;
    Inverter_BitSequence #(.BITS(204), .START(204'b000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000100000000000000000000000000000000000000000000000000000000000000000000000000000000000)) the_BitSequence (.clk(clk), .reset(reset), .tick(age >= 5), .Q(BitSequence_Q_raw));
endmodule

module Inverter_late #(parameter LATE = 0, BITS = 0, START = 0) (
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

module Inverter_Or (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A | B;
endmodule

module Inverter_Nimply (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & ~B;
endmodule

module Inverter_Shift #(parameter BITS = 0, START = 0) (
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

module Inverter_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule

module Inverter_NotAllEqual (
    input  wire A,
    input  wire B,
    input  wire C,
    output wire Y
);
    assign Y = (A ^ B) | (B ^ C);
endmodule

module Inverter_Xor (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A ^ B;
endmodule

module Inverter_BitSequence #(parameter BITS = 0, START = 0) (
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
