// Dice from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Dice (
    input  wire clk,
    input  wire reset,
    output wire C,
    output wire light_Lamp,
    output wire light_Lamp_2,
    output wire light_Lamp_3,
    output wire light_Lamp_4,
    output wire light_Lamp_5,
    output wire light_Lamp_6,
    output wire light_Lamp_7
);
    wire Logic_Generator_Clock_Y;
    wire Logic_Generator_Xor_Y;
    wire Logic_Generator_Not_Y;
    wire Logic_Generator_And_Y;
    wire Logic_Generator_FlipFlopD_Q;
    wire Logic_Generator_FlipFlopD_2_Q;
    wire Logic_Generator_FlipFlopD_3_Q;
    wire Logic_Generator_FlipFlopD_4_Q;
    wire Logic_Die_FlipFlopD_Q;
    wire Logic_Die_FlipFlopD_2_Q;
    wire Logic_Die_FlipFlopD_3_Q;
    wire Logic_Die_Not_Y;
    wire Logic_Die_Not_2_Y;
    wire Logic_Die_Nand_Y;
    wire Logic_Die_And_Y;
    wire Lamp_Y;
    wire Lamp_2_Y;
    wire Lamp_3_Y;
    wire Lamp_4_Y;
    wire Lamp_5_Y;
    wire Lamp_6_Y;
    wire Lamp_7_Y;
    wire Logic_Generator_Clock_Y_raw;
    wire Logic_Generator_Xor_A_late;
    wire Logic_Generator_Xor_B_late;
    wire Logic_Generator_FlipFlopD_2_D_late;
    wire Logic_Generator_FlipFlopD_3_D_late;
    wire Logic_Generator_FlipFlopD_4_D_late;
    wire Logic_Die_FlipFlopD_2_D_late;
    wire Logic_Die_Not_A_late;
    // For what works only once in 60 ticks.
    reg [5:0] turn_60;
    wire tick_60 = turn_60 == 0;
    always @(posedge clk) turn_60 <= reset ? 6'd0 : turn_60 == 6'd59 ? 6'd0 : turn_60 + 1'b1;

    assign Logic_Generator_Clock_Y = Logic_Generator_Clock_Y_raw && tick_60;
    Dice_Clock the_Logic_Generator_Clock (.Y(Logic_Generator_Clock_Y_raw));
    Dice_late #(.LATE(5), .BITS(5), .START(5'b00000)) Logic_Generator_Xor_A_late_wire (.clk(clk), .reset(reset), .A(Logic_Generator_FlipFlopD_3_Q), .Y(Logic_Generator_Xor_A_late));
    Dice_late #(.LATE(6), .BITS(6), .START(6'b000000)) Logic_Generator_Xor_B_late_wire (.clk(clk), .reset(reset), .A(Logic_Generator_FlipFlopD_4_Q), .Y(Logic_Generator_Xor_B_late));
    Dice_Xor the_Logic_Generator_Xor (.A(Logic_Generator_Xor_A_late), .B(Logic_Generator_Xor_B_late), .Y(Logic_Generator_Xor_Y));
    Dice_Not the_Logic_Generator_Not (.A(Logic_Generator_Xor_Y), .Y(Logic_Generator_Not_Y));
    Dice_And the_Logic_Generator_And (.A(Logic_Generator_Clock_Y), .B(Logic_Generator_FlipFlopD_4_Q), .Y(Logic_Generator_And_Y));
    Dice_FlipFlopD #(.START(1'b0)) the_Logic_Generator_FlipFlopD (.clk(clk), .reset(reset), .tick(1'b1), .D(Logic_Generator_Not_Y), .C(Logic_Generator_Clock_Y), .Q(Logic_Generator_FlipFlopD_Q));
    Dice_late #(.LATE(6), .BITS(6), .START(6'b000000)) Logic_Generator_FlipFlopD_2_D_late_wire (.clk(clk), .reset(reset), .A(Logic_Generator_FlipFlopD_Q), .Y(Logic_Generator_FlipFlopD_2_D_late));
    Dice_FlipFlopD #(.START(1'b0)) the_Logic_Generator_FlipFlopD_2 (.clk(clk), .reset(reset), .tick(1'b1), .D(Logic_Generator_FlipFlopD_2_D_late), .C(Logic_Generator_Clock_Y), .Q(Logic_Generator_FlipFlopD_2_Q));
    Dice_late #(.LATE(6), .BITS(6), .START(6'b000000)) Logic_Generator_FlipFlopD_3_D_late_wire (.clk(clk), .reset(reset), .A(Logic_Generator_FlipFlopD_2_Q), .Y(Logic_Generator_FlipFlopD_3_D_late));
    Dice_FlipFlopD #(.START(1'b0)) the_Logic_Generator_FlipFlopD_3 (.clk(clk), .reset(reset), .tick(1'b1), .D(Logic_Generator_FlipFlopD_3_D_late), .C(Logic_Generator_Clock_Y), .Q(Logic_Generator_FlipFlopD_3_Q));
    Dice_late #(.LATE(5), .BITS(5), .START(5'b00000)) Logic_Generator_FlipFlopD_4_D_late_wire (.clk(clk), .reset(reset), .A(Logic_Generator_FlipFlopD_3_Q), .Y(Logic_Generator_FlipFlopD_4_D_late));
    Dice_FlipFlopD #(.START(1'b0)) the_Logic_Generator_FlipFlopD_4 (.clk(clk), .reset(reset), .tick(1'b1), .D(Logic_Generator_FlipFlopD_4_D_late), .C(Logic_Generator_Clock_Y), .Q(Logic_Generator_FlipFlopD_4_Q));
    Dice_FlipFlopD #(.START(1'b0)) the_Logic_Die_FlipFlopD (.clk(clk), .reset(reset), .tick(1'b1), .D(Logic_Die_Not_Y), .C(Logic_Generator_And_Y), .Q(Logic_Die_FlipFlopD_Q));
    Dice_late #(.LATE(4), .BITS(4), .START(4'b0000)) Logic_Die_FlipFlopD_2_D_late_wire (.clk(clk), .reset(reset), .A(Logic_Die_FlipFlopD_Q), .Y(Logic_Die_FlipFlopD_2_D_late));
    Dice_FlipFlopD #(.START(1'b0)) the_Logic_Die_FlipFlopD_2 (.clk(clk), .reset(reset), .tick(1'b1), .D(Logic_Die_FlipFlopD_2_D_late), .C(Logic_Generator_And_Y), .Q(Logic_Die_FlipFlopD_2_Q));
    Dice_FlipFlopD #(.START(1'b0)) the_Logic_Die_FlipFlopD_3 (.clk(clk), .reset(reset), .tick(1'b1), .D(Logic_Die_FlipFlopD_2_Q), .C(Logic_Generator_And_Y), .Q(Logic_Die_FlipFlopD_3_Q));
    Dice_late #(.LATE(21), .BITS(21), .START(21'b000000000000000000000)) Logic_Die_Not_A_late_wire (.clk(clk), .reset(reset), .A(Logic_Die_FlipFlopD_3_Q), .Y(Logic_Die_Not_A_late));
    Dice_Not the_Logic_Die_Not (.A(Logic_Die_Not_A_late), .Y(Logic_Die_Not_Y));
    Dice_Not the_Logic_Die_Not_2 (.A(Logic_Die_FlipFlopD_2_Q), .Y(Logic_Die_Not_2_Y));
    Dice_Nand the_Logic_Die_Nand (.A(Logic_Die_FlipFlopD_3_Q), .B(Logic_Die_Not_2_Y), .Y(Logic_Die_Nand_Y));
    Dice_And the_Logic_Die_And (.A(Logic_Die_Not_2_Y), .B(Logic_Die_FlipFlopD_Q), .Y(Logic_Die_And_Y));
    Dice_Lamp the_Lamp (.A(Logic_Die_FlipFlopD_Q), .Y(Lamp_Y), .light(light_Lamp));
    Dice_Lamp the_Lamp_2 (.A(Logic_Die_FlipFlopD_3_Q), .Y(Lamp_2_Y), .light(light_Lamp_2));
    Dice_Lamp the_Lamp_3 (.A(Logic_Die_Nand_Y), .Y(Lamp_3_Y), .light(light_Lamp_3));
    Dice_Lamp the_Lamp_4 (.A(Logic_Die_And_Y), .Y(Lamp_4_Y), .light(light_Lamp_4));
    Dice_Lamp the_Lamp_5 (.A(Logic_Die_And_Y), .Y(Lamp_5_Y), .light(light_Lamp_5));
    Dice_Lamp the_Lamp_6 (.A(Logic_Die_Nand_Y), .Y(Lamp_6_Y), .light(light_Lamp_6));
    Dice_Lamp the_Lamp_7 (.A(Logic_Die_FlipFlopD_Q), .Y(Lamp_7_Y), .light(light_Lamp_7));
    assign C = Logic_Die_FlipFlopD_Q;
endmodule

module Dice_Clock (
    output wire Y
);
    assign Y = 1'b1;
endmodule

module Dice_late #(parameter LATE = 0, BITS = 0, START = 0) (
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

module Dice_Xor (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A ^ B;
endmodule

module Dice_Not (
    input  wire A,
    output wire Y
);
    assign Y = ~A;
endmodule

module Dice_And (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & B;
endmodule

module Dice_FlipFlopD #(parameter START = 0) (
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

module Dice_Nand (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = ~(A & B);
endmodule

module Dice_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule
