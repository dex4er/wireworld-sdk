// Interrupt from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Interrupt (
    input  wire clk,
    input  wire reset,
    output wire V,
    output wire light_0,
    output wire light_1,
    output wire light_2,
    output wire light_3,
    output wire light_CALL,
    output wire light_SevenSegment_A,
    output wire light_SevenSegment_B,
    output wire light_SevenSegment_C,
    output wire light_SevenSegment_D,
    output wire light_SevenSegment_E,
    output wire light_SevenSegment_F,
    output wire light_SevenSegment_G
);
    wire Clock_Y;
    wire PriorityEncoder_A0;
    wire PriorityEncoder_A1;
    wire PriorityEncoder_V;
    wire FlipFlopT_Q;
    wire _3_Y;
    wire And_Y;
    wire FlipFlopT_2_Q;
    wire _2_Y;
    wire And_2_Y;
    wire FlipFlopT_3_Q;
    wire _1_Y;
    wire And_3_Y;
    wire FlipFlopT_4_Q;
    wire _0_Y;
    wire CALL_Y;

    Interrupt_Clock #(.BITS(128), .START(128'b00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001000000)) the_Clock (.clk(clk), .reset(reset), .tick(1'b1), .Y(Clock_Y));
    Interrupt_PriorityEncoder the_PriorityEncoder (.D0(_0_Y), .D1(_1_Y), .D2(_2_Y), .D3(_3_Y), .A0(PriorityEncoder_A0), .A1(PriorityEncoder_A1), .V(PriorityEncoder_V));
    Interrupt_SevenSegment the_SevenSegment (.B1(PriorityEncoder_A0), .B2(PriorityEncoder_A1), .B4(1'b0), .B8(1'b0), .light_F(light_SevenSegment_F), .light_G(light_SevenSegment_G), .light_E(light_SevenSegment_E), .light_D(light_SevenSegment_D), .light_A(light_SevenSegment_A), .light_B(light_SevenSegment_B), .light_C(light_SevenSegment_C));
    Interrupt_FlipFlopT #(.START(1'b0)) the_FlipFlopT (.clk(clk), .reset(reset), .tick(1'b1), .T(Clock_Y), .Q(FlipFlopT_Q));
    Interrupt_Lamp the_3 (.A(FlipFlopT_Q), .Y(_3_Y), .light(light_3));
    Interrupt_And the_And (.A(Clock_Y), .B(FlipFlopT_Q), .Y(And_Y));
    Interrupt_FlipFlopT #(.START(1'b0)) the_FlipFlopT_2 (.clk(clk), .reset(reset), .tick(1'b1), .T(And_Y), .Q(FlipFlopT_2_Q));
    Interrupt_Lamp the_2 (.A(FlipFlopT_2_Q), .Y(_2_Y), .light(light_2));
    Interrupt_And the_And_2 (.A(And_Y), .B(FlipFlopT_2_Q), .Y(And_2_Y));
    Interrupt_FlipFlopT #(.START(1'b0)) the_FlipFlopT_3 (.clk(clk), .reset(reset), .tick(1'b1), .T(And_2_Y), .Q(FlipFlopT_3_Q));
    Interrupt_Lamp the_1 (.A(FlipFlopT_3_Q), .Y(_1_Y), .light(light_1));
    Interrupt_And the_And_3 (.A(And_2_Y), .B(FlipFlopT_3_Q), .Y(And_3_Y));
    Interrupt_FlipFlopT #(.START(1'b0)) the_FlipFlopT_4 (.clk(clk), .reset(reset), .tick(1'b1), .T(And_3_Y), .Q(FlipFlopT_4_Q));
    Interrupt_Lamp the_0 (.A(FlipFlopT_4_Q), .Y(_0_Y), .light(light_0));
    Interrupt_Lamp the_CALL (.A(PriorityEncoder_V), .Y(CALL_Y), .light(light_CALL));
    assign V = CALL_Y;
endmodule

module Interrupt_Clock #(parameter BITS = 0, START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    output wire Y
);
    reg [BITS-1:0] kept;
    assign Y = kept[0];
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= {kept[0], kept} >> 1;
endmodule

module Interrupt_PriorityEncoder (
    input  wire D0,
    input  wire D1,
    input  wire D2,
    input  wire D3,
    output wire A0,
    output wire A1,
    output wire V
);
    assign A1 = D3 | D2;
    assign A0 = D3 | (D1 & ~D2);
    assign V = D3 | D2 | D1 | D0;
endmodule

module Interrupt_SevenSegment (
    input  wire B1,
    input  wire B2,
    input  wire B4,
    input  wire B8,
    output wire light_F,
    output wire light_G,
    output wire light_E,
    output wire light_D,
    output wire light_A,
    output wire light_B,
    output wire light_C
);
    reg [6:0] word;
    assign {light_G, light_F, light_E, light_D, light_C, light_B, light_A} = word;
    always @*
        case ({B8, B4, B2, B1})
            4'd0: word = 7'b0111111;
            4'd1: word = 7'b0000110;
            4'd2: word = 7'b1011011;
            4'd3: word = 7'b1001111;
            4'd4: word = 7'b1100110;
            4'd5: word = 7'b1101101;
            4'd6: word = 7'b1111101;
            4'd7: word = 7'b0000111;
            4'd8: word = 7'b1111111;
            4'd9: word = 7'b1101111;
            4'd10: word = 7'b1110111;
            4'd11: word = 7'b1111100;
            4'd12: word = 7'b0111001;
            4'd13: word = 7'b1011110;
            4'd14: word = 7'b1111001;
            4'd15: word = 7'b1110001;
            default: word = 7'd0;
        endcase
endmodule

module Interrupt_FlipFlopT #(parameter START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire T,
    output wire Q
);
    reg kept;
    assign Q = kept;
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= kept ^ T;
endmodule

module Interrupt_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule

module Interrupt_And (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & B;
endmodule
