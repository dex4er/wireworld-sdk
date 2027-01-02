// Message from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Message (
    input  wire clk,
    input  wire reset,
    output wire light_SevenSegment_A,
    output wire light_SevenSegment_B,
    output wire light_SevenSegment_C,
    output wire light_SevenSegment_D,
    output wire light_SevenSegment_E,
    output wire light_SevenSegment_F,
    output wire light_SevenSegment_G
);
    wire Clock_Y;
    wire Rom_Q0;
    wire Rom_Q1;
    wire Rom_Q2;
    wire Rom_Q3;
    wire FlipFlopT_Q;
    wire And_Y;
    wire FlipFlopT_2_Q;
    wire And_2_Y;
    wire FlipFlopT_3_Q;

    Message_Clock #(.BITS(128), .START(128'b00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001000000)) the_Clock (.clk(clk), .reset(reset), .tick(1'b1), .Y(Clock_Y));
    Message_Rom #(.PASSING(4'd3), .START(4'd0), .STAGE0(1'b0), .STAGE1(2'b00), .STAGE2(4'b0000)) the_Rom (.clk(clk), .reset(reset), .tick(1'b1), .A0(FlipFlopT_Q), .A1(FlipFlopT_2_Q), .A2(FlipFlopT_3_Q), .Q0(Rom_Q0), .Q1(Rom_Q1), .Q2(Rom_Q2), .Q3(Rom_Q3));
    Message_SevenSegment the_SevenSegment (.B1(Rom_Q0), .B2(Rom_Q1), .B4(Rom_Q2), .B8(Rom_Q3), .light_F(light_SevenSegment_F), .light_G(light_SevenSegment_G), .light_E(light_SevenSegment_E), .light_D(light_SevenSegment_D), .light_A(light_SevenSegment_A), .light_B(light_SevenSegment_B), .light_C(light_SevenSegment_C));
    Message_FlipFlopT #(.START(1'b0)) the_FlipFlopT (.clk(clk), .reset(reset), .tick(1'b1), .T(Clock_Y), .Q(FlipFlopT_Q));
    Message_And the_And (.A(Clock_Y), .B(FlipFlopT_Q), .Y(And_Y));
    Message_FlipFlopT #(.START(1'b0)) the_FlipFlopT_2 (.clk(clk), .reset(reset), .tick(1'b1), .T(And_Y), .Q(FlipFlopT_2_Q));
    Message_And the_And_2 (.A(And_Y), .B(FlipFlopT_2_Q), .Y(And_2_Y));
    Message_FlipFlopT #(.START(1'b0)) the_FlipFlopT_3 (.clk(clk), .reset(reset), .tick(1'b1), .T(And_2_Y), .Q(FlipFlopT_3_Q));
endmodule

module Message_Clock #(parameter BITS = 0, START = 0) (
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

module Message_Rom #(parameter PASSING = 0, START = 0, STAGE0 = 0, STAGE1 = 0, STAGE2 = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire A0,
    input  wire A1,
    input  wire A2,
    output wire Q0,
    output wire Q1,
    output wire Q2,
    output wire Q3
);
    reg [3:0] passing, found;
    wire pulse0 = passing == 4'd0;
    reg [0:0] stage0;
    wire pulse1 = stage0[0] | (pulse0 & ~A0);
    reg [1:0] stage1;
    wire pulse2 = stage1[0] | (pulse1 & ~A1);
    reg [3:0] stage2;
    wire pulse3 = stage2[0] | (pulse2 & ~A2);
    reg [3:0] word;
    assign {Q3, Q2, Q1, Q0} = word;
    always @*
        case (found)
            4'd0: word = 4'b1101;
            4'd1: word = 4'b1110;
            4'd2: word = 4'b1010;
            4'd3: word = 4'b1101;
            4'd4: word = 4'b1100;
            4'd5: word = 4'b0000;
            4'd6: word = 4'b1101;
            4'd7: word = 4'b1110;
            default: word = 4'd0;
        endcase

    always @(posedge clk)
        if (reset) passing <= PASSING;
        else if (tick) passing <= passing + 4'd1;

    always @(posedge clk)
        if (reset) stage0 <= STAGE0;
        else if (tick) stage0 <= {pulse0 & A0, stage0} >> 1;

    always @(posedge clk)
        if (reset) stage1 <= STAGE1;
        else if (tick) stage1 <= {pulse1 & A1, stage1} >> 1;

    always @(posedge clk)
        if (reset) stage2 <= STAGE2;
        else if (tick) stage2 <= {pulse2 & A2, stage2} >> 1;

    always @(posedge clk)
        if (reset) found <= START;
        else if (tick) found <= pulse3 ? passing : found;
endmodule

module Message_SevenSegment (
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

module Message_FlipFlopT #(parameter START = 0) (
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

module Message_And (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & B;
endmodule
