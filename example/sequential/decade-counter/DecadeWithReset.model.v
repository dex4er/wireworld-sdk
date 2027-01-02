// DecadeWithReset from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module DecadeWithReset (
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
    wire Counter_Q0;
    wire Counter_Q1;
    wire Counter_Q2;
    wire Counter_Q3;
    wire Counter_Carry;
    wire And_Y;
    wire And_2_Y;
    wire And_A_late;
    wire And_2_B_late;

    DecadeWithReset_Clock #(.BITS(128), .START(128'b00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000100000)) the_Clock (.clk(clk), .reset(reset), .tick(1'b1), .Y(Clock_Y));
    DecadeWithReset_Counter #(.START(4'd0), .OVER(1'b0)) the_Counter (.clk(clk), .reset(reset), .tick(1'b1), .C(Clock_Y), .R(And_2_Y), .Q0(Counter_Q0), .Q1(Counter_Q1), .Q2(Counter_Q2), .Q3(Counter_Q3), .Carry(Counter_Carry));
    DecadeWithReset_late #(.LATE(42), .BITS(42), .START(42'b000000000000000000000000000000000000000000)) And_A_late_wire (.clk(clk), .reset(reset), .A(Counter_Q0), .Y(And_A_late));
    DecadeWithReset_And the_And (.A(And_A_late), .B(Clock_Y), .Y(And_Y));
    DecadeWithReset_late #(.LATE(68), .BITS(68), .START(68'b00000000000000000000000000000000000000000000000000000000000000000000)) And_2_B_late_wire (.clk(clk), .reset(reset), .A(Counter_Q3), .Y(And_2_B_late));
    DecadeWithReset_And the_And_2 (.A(And_Y), .B(And_2_B_late), .Y(And_2_Y));
    DecadeWithReset_SevenSegment the_SevenSegment (.B1(Counter_Q0), .B2(Counter_Q1), .B4(Counter_Q2), .B8(Counter_Q3), .light_F(light_SevenSegment_F), .light_G(light_SevenSegment_G), .light_E(light_SevenSegment_E), .light_D(light_SevenSegment_D), .light_A(light_SevenSegment_A), .light_B(light_SevenSegment_B), .light_C(light_SevenSegment_C));
endmodule

module DecadeWithReset_Clock #(parameter BITS = 0, START = 0) (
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

module DecadeWithReset_Counter #(parameter START = 0, OVER = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire C,
    input  wire R,
    output wire Q0,
    output wire Q1,
    output wire Q2,
    output wire Q3,
    output wire Carry
);
    reg [3:0] number;
    reg over;
    wire [4:0] following = R ? 5'd0 : {1'b0, number} + {4'd0, C};
    assign {Q3, Q2, Q1, Q0} = number;
    assign Carry = over;
    always @(posedge clk)
        if (reset) number <= START;
        else if (tick) number <= following[3:0];
    always @(posedge clk)
        if (reset) over <= OVER;
        else if (tick) over <= following[4];
endmodule

module DecadeWithReset_late #(parameter LATE = 0, BITS = 0, START = 0) (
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

module DecadeWithReset_And (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & B;
endmodule

module DecadeWithReset_SevenSegment (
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
