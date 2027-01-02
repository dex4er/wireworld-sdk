// DecadeCounter from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module DecadeCounter (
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
    wire FlipFlopT_Q;
    wire And_Y;
    wire CrossAnd_Y;
    wire Nimply_Y;
    wire FlipFlopT_2_Q;
    wire And_2_Y;
    wire FlipFlopT_3_Q;
    wire And_3_Y;
    wire FlipFlopJK_Q;
    wire CrossAnd_A_late;
    wire And_2_B_late;
    wire And_3_B_late;

    DecadeCounter_Clock #(.BITS(128), .START(128'b00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000100)) the_Clock (.clk(clk), .reset(reset), .tick(1'b1), .Y(Clock_Y));
    DecadeCounter_FlipFlopT #(.START(1'b0)) the_FlipFlopT (.clk(clk), .reset(reset), .tick(1'b1), .T(Clock_Y), .Q(FlipFlopT_Q));
    DecadeCounter_And the_And (.A(Clock_Y), .B(FlipFlopT_Q), .Y(And_Y));
    DecadeCounter_late #(.LATE(45), .BITS(45), .START(45'b000000000000000000000000000000000000000000000)) CrossAnd_A_late_wire (.clk(clk), .reset(reset), .A(FlipFlopJK_Q), .Y(CrossAnd_A_late));
    DecadeCounter_CrossAnd the_CrossAnd (.A(CrossAnd_A_late), .B(And_Y), .Y(CrossAnd_Y), .Z());
    DecadeCounter_Nimply the_Nimply (.A(And_Y), .B(CrossAnd_A_late), .Y(Nimply_Y));
    DecadeCounter_FlipFlopT #(.START(1'b0)) the_FlipFlopT_2 (.clk(clk), .reset(reset), .tick(1'b1), .T(Nimply_Y), .Q(FlipFlopT_2_Q));
    DecadeCounter_late #(.LATE(3), .BITS(3), .START(3'b000)) And_2_B_late_wire (.clk(clk), .reset(reset), .A(FlipFlopT_2_Q), .Y(And_2_B_late));
    DecadeCounter_And the_And_2 (.A(Nimply_Y), .B(And_2_B_late), .Y(And_2_Y));
    DecadeCounter_FlipFlopT #(.START(1'b0)) the_FlipFlopT_3 (.clk(clk), .reset(reset), .tick(1'b1), .T(And_2_Y), .Q(FlipFlopT_3_Q));
    DecadeCounter_late #(.LATE(5), .BITS(5), .START(5'b00000)) And_3_B_late_wire (.clk(clk), .reset(reset), .A(FlipFlopT_3_Q), .Y(And_3_B_late));
    DecadeCounter_And the_And_3 (.A(And_2_Y), .B(And_3_B_late), .Y(And_3_Y));
    DecadeCounter_FlipFlopJK #(.START(1'b0)) the_FlipFlopJK (.clk(clk), .reset(reset), .tick(1'b1), .J(And_3_Y), .K(CrossAnd_Y), .Q(FlipFlopJK_Q));
    DecadeCounter_SevenSegment the_SevenSegment (.B1(FlipFlopT_Q), .B2(FlipFlopT_2_Q), .B4(FlipFlopT_3_Q), .B8(FlipFlopJK_Q), .light_F(light_SevenSegment_F), .light_G(light_SevenSegment_G), .light_E(light_SevenSegment_E), .light_D(light_SevenSegment_D), .light_A(light_SevenSegment_A), .light_B(light_SevenSegment_B), .light_C(light_SevenSegment_C));
endmodule

module DecadeCounter_Clock #(parameter BITS = 0, START = 0) (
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

module DecadeCounter_FlipFlopT #(parameter START = 0) (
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

module DecadeCounter_And (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & B;
endmodule

module DecadeCounter_late #(parameter LATE = 0, BITS = 0, START = 0) (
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

module DecadeCounter_CrossAnd (
    input  wire A,
    input  wire B,
    output wire Y,
    output wire Z
);
    assign Y = A & B;
    assign Z = A;
endmodule

module DecadeCounter_Nimply (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & ~B;
endmodule

module DecadeCounter_FlipFlopJK #(parameter START = 0) (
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

module DecadeCounter_SevenSegment (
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
