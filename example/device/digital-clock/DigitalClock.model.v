// DigitalClock from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module DigitalClock (
    input  wire clk,
    input  wire reset,
    output wire light_Pixel,
    output wire light_Pixel_2,
    output wire light_SevenSegment_2_A,
    output wire light_SevenSegment_2_B,
    output wire light_SevenSegment_2_C,
    output wire light_SevenSegment_2_D,
    output wire light_SevenSegment_2_E,
    output wire light_SevenSegment_2_F,
    output wire light_SevenSegment_2_G,
    output wire light_SevenSegment_3_A,
    output wire light_SevenSegment_3_B,
    output wire light_SevenSegment_3_C,
    output wire light_SevenSegment_3_D,
    output wire light_SevenSegment_3_E,
    output wire light_SevenSegment_3_F,
    output wire light_SevenSegment_3_G,
    output wire light_SevenSegment_4_A,
    output wire light_SevenSegment_4_B,
    output wire light_SevenSegment_4_C,
    output wire light_SevenSegment_4_D,
    output wire light_SevenSegment_4_E,
    output wire light_SevenSegment_4_F,
    output wire light_SevenSegment_4_G,
    output wire light_SevenSegment_A,
    output wire light_SevenSegment_B,
    output wire light_SevenSegment_C,
    output wire light_SevenSegment_D,
    output wire light_SevenSegment_E,
    output wire light_SevenSegment_F,
    output wire light_SevenSegment_G
);
    wire Clock_Y;
    wire FlipFlopT_Q;
    wire Nimply_Y;
    wire Units_FlipFlopT_Q;
    wire Units_And_Y;
    wire Units_CrossAnd_Y;
    wire Units_Nimply_Y;
    wire Units_FlipFlopT_2_Q;
    wire Units_And_2_Y;
    wire Units_FlipFlopT_3_Q;
    wire Units_And_3_Y;
    wire Units_FlipFlopJK_Q;
    wire Units_Shift_Y;
    wire Tens_FlipFlopT_Q;
    wire Tens_And_Y;
    wire Tens_CrossAnd_Y;
    wire Tens_Nimply_Y;
    wire Tens_FlipFlopT_2_Q;
    wire Tens_And_2_Y;
    wire Tens_FlipFlopJK_Q;
    wire Tens_Shift_Y;
    wire Delay_Y;
    wire Hours_FlipFlopT_Q;
    wire Hours_And_Y;
    wire Hours_CrossAnd_Y;
    wire Hours_Nimply_Y;
    wire Hours_FlipFlopT_2_Q;
    wire Hours_And_2_Y;
    wire Hours_Nimply_2_Y;
    wire Hours_FlipFlopT_3_Q;
    wire Hours_And_3_Y;
    wire Hours_FlipFlopJK_Q;
    wire Hours_Shift_Y;
    wire Hours_FlipFlopT_4_Q;
    wire Hours_And_4_Y;
    wire Hours_FlipFlopJK_2_Q;
    wire Delay_2_Y;
    wire Doubler_Y;
    wire Units_And_B_late;
    wire Units_Cross_A_late;
    wire Units_And_2_B_late;
    wire Units_And_3_B_late;
    wire Tens_And_B_late;
    wire Tens_Cross_A_late;
    wire Tens_And_2_B_late;
    wire Units_Cross_B_late;
    wire Hours_And_B_late;
    wire Hours_Cross_A_late;
    wire Hours_And_2_B_late;
    wire Hours_Cross_4_B_late;
    wire Hours_And_3_B_late;
    wire Hours_Cross_B_late;
    wire Hours_And_4_B_late;
    wire Tens_Cross_B_late;

    DigitalClock_Clock #(.BITS(336), .START(336'b000000000100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000)) the_Clock (.clk(clk), .reset(reset), .tick(1'b1), .Y(Clock_Y));
    DigitalClock_FlipFlopT #(.START(1'b1)) the_FlipFlopT (.clk(clk), .reset(reset), .tick(1'b1), .T(Clock_Y), .Q(FlipFlopT_Q));
    DigitalClock_Nimply the_Nimply (.A(Clock_Y), .B(FlipFlopT_Q), .Y(Nimply_Y));
    DigitalClock_FlipFlopT #(.START(1'b1)) the_Units_FlipFlopT (.clk(clk), .reset(reset), .tick(1'b1), .T(Nimply_Y), .Q(Units_FlipFlopT_Q));
    DigitalClock_late #(.LATE(19), .BITS(19), .START(19'b1111111111111111111)) Units_And_B_late_wire (.clk(clk), .reset(reset), .A(Units_FlipFlopT_Q), .Y(Units_And_B_late));
    DigitalClock_And the_Units_And (.A(Nimply_Y), .B(Units_And_B_late), .Y(Units_And_Y));
    DigitalClock_late #(.LATE(53), .BITS(53), .START(53'b00000000000000000000000000000000000000000000000000000)) Units_Cross_A_late_wire (.clk(clk), .reset(reset), .A(Units_FlipFlopJK_Q), .Y(Units_Cross_A_late));
    DigitalClock_CrossAnd the_Units_CrossAnd (.A(Units_Cross_A_late), .B(Units_And_Y), .Y(Units_CrossAnd_Y), .Z());
    DigitalClock_Nimply the_Units_Nimply (.A(Units_And_Y), .B(Units_Cross_A_late), .Y(Units_Nimply_Y));
    DigitalClock_FlipFlopT #(.START(1'b1)) the_Units_FlipFlopT_2 (.clk(clk), .reset(reset), .tick(1'b1), .T(Units_Nimply_Y), .Q(Units_FlipFlopT_2_Q));
    DigitalClock_late #(.LATE(3), .BITS(3), .START(3'b111)) Units_And_2_B_late_wire (.clk(clk), .reset(reset), .A(Units_FlipFlopT_2_Q), .Y(Units_And_2_B_late));
    DigitalClock_And the_Units_And_2 (.A(Units_Nimply_Y), .B(Units_And_2_B_late), .Y(Units_And_2_Y));
    DigitalClock_FlipFlopT #(.START(1'b1)) the_Units_FlipFlopT_3 (.clk(clk), .reset(reset), .tick(1'b1), .T(Units_And_2_Y), .Q(Units_FlipFlopT_3_Q));
    DigitalClock_late #(.LATE(2), .BITS(2), .START(2'b11)) Units_And_3_B_late_wire (.clk(clk), .reset(reset), .A(Units_FlipFlopT_3_Q), .Y(Units_And_3_B_late));
    DigitalClock_And the_Units_And_3 (.A(Units_And_2_Y), .B(Units_And_3_B_late), .Y(Units_And_3_Y));
    DigitalClock_FlipFlopJK #(.START(1'b0)) the_Units_FlipFlopJK (.clk(clk), .reset(reset), .tick(1'b1), .J(Units_And_3_Y), .K(Units_CrossAnd_Y), .Q(Units_FlipFlopJK_Q));
    DigitalClock_Shift #(.BITS(1), .START(1'b0)) the_Units_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(Units_CrossAnd_Y), .Y(Units_Shift_Y));
    DigitalClock_FlipFlopT #(.START(1'b1)) the_Tens_FlipFlopT (.clk(clk), .reset(reset), .tick(1'b1), .T(Delay_Y), .Q(Tens_FlipFlopT_Q));
    DigitalClock_late #(.LATE(23), .BITS(23), .START(23'b11111111111111111111111)) Tens_And_B_late_wire (.clk(clk), .reset(reset), .A(Tens_FlipFlopT_Q), .Y(Tens_And_B_late));
    DigitalClock_And the_Tens_And (.A(Delay_Y), .B(Tens_And_B_late), .Y(Tens_And_Y));
    DigitalClock_late #(.LATE(49), .BITS(49), .START(49'b0000000000000000000000000000000000000000000000000)) Tens_Cross_A_late_wire (.clk(clk), .reset(reset), .A(Tens_FlipFlopJK_Q), .Y(Tens_Cross_A_late));
    DigitalClock_CrossAnd the_Tens_CrossAnd (.A(Tens_Cross_A_late), .B(Tens_And_Y), .Y(Tens_CrossAnd_Y), .Z());
    DigitalClock_Nimply the_Tens_Nimply (.A(Tens_And_Y), .B(Tens_Cross_A_late), .Y(Tens_Nimply_Y));
    DigitalClock_FlipFlopT #(.START(1'b1)) the_Tens_FlipFlopT_2 (.clk(clk), .reset(reset), .tick(1'b1), .T(Tens_Nimply_Y), .Q(Tens_FlipFlopT_2_Q));
    DigitalClock_late #(.LATE(9), .BITS(9), .START(9'b111111111)) Tens_And_2_B_late_wire (.clk(clk), .reset(reset), .A(Tens_FlipFlopT_2_Q), .Y(Tens_And_2_B_late));
    DigitalClock_And the_Tens_And_2 (.A(Tens_Nimply_Y), .B(Tens_And_2_B_late), .Y(Tens_And_2_Y));
    DigitalClock_FlipFlopJK #(.START(1'b0)) the_Tens_FlipFlopJK (.clk(clk), .reset(reset), .tick(1'b1), .J(Tens_And_2_Y), .K(Tens_CrossAnd_Y), .Q(Tens_FlipFlopJK_Q));
    DigitalClock_Shift #(.BITS(1), .START(1'b0)) the_Tens_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(Tens_CrossAnd_Y), .Y(Tens_Shift_Y));
    DigitalClock_late #(.LATE(26), .BITS(26), .START(26'b00000000000000000000000000)) Units_Cross_B_late_wire (.clk(clk), .reset(reset), .A(Units_Shift_Y), .Y(Units_Cross_B_late));
    DigitalClock_Delay the_Delay (.A(Units_Cross_B_late), .Y(Delay_Y));
    DigitalClock_FlipFlopT #(.START(1'b1)) the_Hours_FlipFlopT (.clk(clk), .reset(reset), .tick(1'b1), .T(Delay_2_Y), .Q(Hours_FlipFlopT_Q));
    DigitalClock_late #(.LATE(7), .BITS(7), .START(7'b1111111)) Hours_And_B_late_wire (.clk(clk), .reset(reset), .A(Hours_FlipFlopT_Q), .Y(Hours_And_B_late));
    DigitalClock_And the_Hours_And (.A(Delay_2_Y), .B(Hours_And_B_late), .Y(Hours_And_Y));
    DigitalClock_late #(.LATE(94), .BITS(94), .START(94'b0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000)) Hours_Cross_A_late_wire (.clk(clk), .reset(reset), .A(Hours_FlipFlopJK_Q), .Y(Hours_Cross_A_late));
    DigitalClock_CrossAnd the_Hours_CrossAnd (.A(Hours_Cross_A_late), .B(Hours_And_Y), .Y(Hours_CrossAnd_Y), .Z());
    DigitalClock_Nimply the_Hours_Nimply (.A(Hours_And_Y), .B(Hours_Cross_A_late), .Y(Hours_Nimply_Y));
    DigitalClock_FlipFlopT #(.START(1'b0)) the_Hours_FlipFlopT_2 (.clk(clk), .reset(reset), .tick(1'b1), .T(Hours_Nimply_Y), .Q(Hours_FlipFlopT_2_Q));
    DigitalClock_late #(.LATE(2), .BITS(2), .START(2'b00)) Hours_And_2_B_late_wire (.clk(clk), .reset(reset), .A(Hours_FlipFlopT_2_Q), .Y(Hours_And_2_B_late));
    DigitalClock_And the_Hours_And_2 (.A(Hours_Nimply_Y), .B(Hours_And_2_B_late), .Y(Hours_And_2_Y));
    DigitalClock_late #(.LATE(52), .BITS(52), .START(52'b1111111111111111111111111111111111111111111111111111)) Hours_Cross_4_B_late_wire (.clk(clk), .reset(reset), .A(Hours_FlipFlopJK_2_Q), .Y(Hours_Cross_4_B_late));
    DigitalClock_Nimply the_Hours_Nimply_2 (.A(Hours_And_2_Y), .B(Hours_Cross_4_B_late), .Y(Hours_Nimply_2_Y));
    DigitalClock_FlipFlopT #(.START(1'b0)) the_Hours_FlipFlopT_3 (.clk(clk), .reset(reset), .tick(1'b1), .T(Hours_Nimply_2_Y), .Q(Hours_FlipFlopT_3_Q));
    DigitalClock_late #(.LATE(3), .BITS(3), .START(3'b000)) Hours_And_3_B_late_wire (.clk(clk), .reset(reset), .A(Hours_FlipFlopT_3_Q), .Y(Hours_And_3_B_late));
    DigitalClock_And the_Hours_And_3 (.A(Hours_Nimply_2_Y), .B(Hours_And_3_B_late), .Y(Hours_And_3_Y));
    DigitalClock_FlipFlopJK #(.START(1'b0)) the_Hours_FlipFlopJK (.clk(clk), .reset(reset), .tick(1'b1), .J(Hours_And_3_Y), .K(Hours_CrossAnd_Y), .Q(Hours_FlipFlopJK_Q));
    DigitalClock_Shift #(.BITS(1), .START(1'b0)) the_Hours_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(Hours_CrossAnd_Y), .Y(Hours_Shift_Y));
    DigitalClock_late #(.LATE(24), .BITS(24), .START(24'b000000000000000000000000)) Hours_Cross_B_late_wire (.clk(clk), .reset(reset), .A(Hours_Shift_Y), .Y(Hours_Cross_B_late));
    DigitalClock_FlipFlopT #(.START(1'b0)) the_Hours_FlipFlopT_4 (.clk(clk), .reset(reset), .tick(1'b1), .T(Hours_Cross_B_late), .Q(Hours_FlipFlopT_4_Q));
    DigitalClock_late #(.LATE(9), .BITS(9), .START(9'b000000000)) Hours_And_4_B_late_wire (.clk(clk), .reset(reset), .A(Hours_FlipFlopT_4_Q), .Y(Hours_And_4_B_late));
    DigitalClock_And the_Hours_And_4 (.A(Hours_Cross_B_late), .B(Hours_And_4_B_late), .Y(Hours_And_4_Y));
    DigitalClock_FlipFlopJK #(.START(1'b1)) the_Hours_FlipFlopJK_2 (.clk(clk), .reset(reset), .tick(1'b1), .J(Hours_And_4_Y), .K(Hours_And_2_Y), .Q(Hours_FlipFlopJK_2_Q));
    DigitalClock_late #(.LATE(24), .BITS(24), .START(24'b000000000000000000000000)) Tens_Cross_B_late_wire (.clk(clk), .reset(reset), .A(Tens_Shift_Y), .Y(Tens_Cross_B_late));
    DigitalClock_Delay the_Delay_2 (.A(Tens_Cross_B_late), .Y(Delay_2_Y));
    DigitalClock_SevenSegment the_SevenSegment (.B1(Hours_FlipFlopT_4_Q), .B2(Hours_FlipFlopJK_2_Q), .B4(1'b0), .B8(1'b0), .light_F(light_SevenSegment_F), .light_G(light_SevenSegment_G), .light_E(light_SevenSegment_E), .light_D(light_SevenSegment_D), .light_A(light_SevenSegment_A), .light_B(light_SevenSegment_B), .light_C(light_SevenSegment_C));
    DigitalClock_SevenSegment the_SevenSegment_2 (.B1(Hours_FlipFlopT_Q), .B2(Hours_FlipFlopT_2_Q), .B4(Hours_FlipFlopT_3_Q), .B8(Hours_FlipFlopJK_Q), .light_F(light_SevenSegment_2_F), .light_G(light_SevenSegment_2_G), .light_E(light_SevenSegment_2_E), .light_D(light_SevenSegment_2_D), .light_A(light_SevenSegment_2_A), .light_B(light_SevenSegment_2_B), .light_C(light_SevenSegment_2_C));
    DigitalClock_SevenSegment the_SevenSegment_3 (.B1(Tens_FlipFlopT_Q), .B2(Tens_FlipFlopT_2_Q), .B4(Tens_FlipFlopJK_Q), .B8(1'b0), .light_F(light_SevenSegment_3_F), .light_G(light_SevenSegment_3_G), .light_E(light_SevenSegment_3_E), .light_D(light_SevenSegment_3_D), .light_A(light_SevenSegment_3_A), .light_B(light_SevenSegment_3_B), .light_C(light_SevenSegment_3_C));
    DigitalClock_SevenSegment the_SevenSegment_4 (.B1(Units_FlipFlopT_Q), .B2(Units_FlipFlopT_2_Q), .B4(Units_FlipFlopT_3_Q), .B8(Units_FlipFlopJK_Q), .light_F(light_SevenSegment_4_F), .light_G(light_SevenSegment_4_G), .light_E(light_SevenSegment_4_E), .light_D(light_SevenSegment_4_D), .light_A(light_SevenSegment_4_A), .light_B(light_SevenSegment_4_B), .light_C(light_SevenSegment_4_C));
    DigitalClock_Doubler the_Doubler (.A(FlipFlopT_Q), .Y(Doubler_Y));
    DigitalClock_Pixel the_Pixel (.A(Doubler_Y), .light(light_Pixel));
    DigitalClock_Pixel the_Pixel_2 (.A(Doubler_Y), .light(light_Pixel_2));
endmodule

module DigitalClock_Clock #(parameter BITS = 0, START = 0) (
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

module DigitalClock_FlipFlopT #(parameter START = 0) (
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

module DigitalClock_Nimply (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & ~B;
endmodule

module DigitalClock_late #(parameter LATE = 0, BITS = 0, START = 0) (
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

module DigitalClock_And (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & B;
endmodule

module DigitalClock_CrossAnd (
    input  wire A,
    input  wire B,
    output wire Y,
    output wire Z
);
    assign Y = A & B;
    assign Z = A;
endmodule

module DigitalClock_FlipFlopJK #(parameter START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire J,
    input  wire K,
    output wire Q
);
    reg kept;
    assign Q = kept;
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= kept ? ~K : J;
endmodule

module DigitalClock_Shift #(parameter BITS = 0, START = 0) (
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

module DigitalClock_Delay (
    input  wire A,
    output wire Y
);
    wire [1:0] Y_for = 2'b10;
    assign Y = Y_for[{A}];
endmodule

module DigitalClock_SevenSegment (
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

module DigitalClock_Doubler (
    input  wire A,
    output wire Y
);
    assign Y = A;
endmodule

module DigitalClock_Pixel (
    input  wire A,
    output wire light
);
    assign light = A;
endmodule
