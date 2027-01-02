// Addition from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Addition (
    input  wire clk,
    input  wire reset,
    output wire S,
    output wire light_Equals_Bar,
    output wire light_Equals_Bar_2,
    output wire light_Plus_Bar,
    output wire light_Plus_Bar_2,
    output wire light_Plus_Bar_3,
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
    output wire light_SevenSegment_A,
    output wire light_SevenSegment_B,
    output wire light_SevenSegment_C,
    output wire light_SevenSegment_D,
    output wire light_SevenSegment_E,
    output wire light_SevenSegment_F,
    output wire light_SevenSegment_G
);
    wire BitSequence_Q;
    wire BitSequence_2_Q;
    wire Clock_Y;
    wire SerialAdder_S;
    wire Deserializer_Q0;
    wire Deserializer_Q1;
    wire Deserializer_Q2;
    wire Deserializer_Q3;
    wire Deserializer_2_Q0;
    wire Deserializer_2_Q1;
    wire Deserializer_2_Q2;
    wire Deserializer_2_Q3;
    wire Deserializer_3_Q0;
    wire Deserializer_3_Q1;
    wire Deserializer_3_Q2;
    wire Deserializer_3_Q3;

    Addition_BitSequence #(.BITS(88), .START(88'b0000001000000000000001000000011100000001000001000000001000000000000000110000010100000001)) the_BitSequence (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_Q));
    Addition_BitSequence #(.BITS(88), .START(88'b0000001000000000000000010000001000000001000000110000011000000001000000110000010000000010)) the_BitSequence_2 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_2_Q));
    Addition_Clock #(.BITS(272), .START(272'b00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000010000)) the_Clock (.clk(clk), .reset(reset), .tick(1'b1), .Y(Clock_Y));
    Addition_SerialAdder #(.START(1'b0)) the_SerialAdder (.clk(clk), .reset(reset), .tick(1'b1), .A(BitSequence_Q), .B(BitSequence_2_Q), .S(SerialAdder_S));
    Addition_Deserializer #(.PASSED(4'b0000), .START(4'b0000)) the_Deserializer (.clk(clk), .reset(reset), .tick(1'b1), .D(BitSequence_Q), .C(Clock_Y), .Q0(Deserializer_Q0), .Q1(Deserializer_Q1), .Q2(Deserializer_Q2), .Q3(Deserializer_Q3));
    Addition_SevenSegment the_SevenSegment (.B1(Deserializer_Q0), .B2(Deserializer_Q1), .B4(Deserializer_Q2), .B8(Deserializer_Q3), .light_F(light_SevenSegment_F), .light_G(light_SevenSegment_G), .light_E(light_SevenSegment_E), .light_D(light_SevenSegment_D), .light_A(light_SevenSegment_A), .light_B(light_SevenSegment_B), .light_C(light_SevenSegment_C));
    Addition_Deserializer #(.PASSED(4'b0000), .START(4'b0000)) the_Deserializer_2 (.clk(clk), .reset(reset), .tick(1'b1), .D(BitSequence_2_Q), .C(Clock_Y), .Q0(Deserializer_2_Q0), .Q1(Deserializer_2_Q1), .Q2(Deserializer_2_Q2), .Q3(Deserializer_2_Q3));
    Addition_SevenSegment the_SevenSegment_2 (.B1(Deserializer_2_Q0), .B2(Deserializer_2_Q1), .B4(Deserializer_2_Q2), .B8(Deserializer_2_Q3), .light_F(light_SevenSegment_2_F), .light_G(light_SevenSegment_2_G), .light_E(light_SevenSegment_2_E), .light_D(light_SevenSegment_2_D), .light_A(light_SevenSegment_2_A), .light_B(light_SevenSegment_2_B), .light_C(light_SevenSegment_2_C));
    Addition_Deserializer #(.PASSED(4'b0000), .START(4'b0000)) the_Deserializer_3 (.clk(clk), .reset(reset), .tick(1'b1), .D(SerialAdder_S), .C(Clock_Y), .Q0(Deserializer_3_Q0), .Q1(Deserializer_3_Q1), .Q2(Deserializer_3_Q2), .Q3(Deserializer_3_Q3));
    Addition_SevenSegment the_SevenSegment_3 (.B1(Deserializer_3_Q0), .B2(Deserializer_3_Q1), .B4(Deserializer_3_Q2), .B8(Deserializer_3_Q3), .light_F(light_SevenSegment_3_F), .light_G(light_SevenSegment_3_G), .light_E(light_SevenSegment_3_E), .light_D(light_SevenSegment_3_D), .light_A(light_SevenSegment_3_A), .light_B(light_SevenSegment_3_B), .light_C(light_SevenSegment_3_C));
    Addition_Plus the_Plus (.light_Bar(light_Plus_Bar), .light_Bar_2(light_Plus_Bar_2), .light_Bar_3(light_Plus_Bar_3));
    Addition_Equals the_Equals (.light_Bar(light_Equals_Bar), .light_Bar_2(light_Equals_Bar_2));
    assign S = SerialAdder_S;
endmodule

module Addition_BitSequence #(parameter BITS = 0, START = 0) (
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

module Addition_Clock #(parameter BITS = 0, START = 0) (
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

module Addition_SerialAdder #(parameter START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire A,
    input  wire B,
    output wire S
);
    reg carry;
    assign S = A ^ B ^ carry;
    always @(posedge clk)
        if (reset) carry <= START;
        else if (tick) carry <= (A & B) | (carry & (A | B));
endmodule

module Addition_Deserializer #(parameter PASSED = 0, START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire D,
    input  wire C,
    output wire Q0,
    output wire Q1,
    output wire Q2,
    output wire Q3
);
    reg [3:0] passed, kept;
    assign {Q3, Q2, Q1, Q0} = kept;
    always @(posedge clk)
        if (reset) passed <= PASSED;
        else if (tick) passed <= {D, passed} >> 1;
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= C ? passed : kept;
endmodule

module Addition_SevenSegment (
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

module Addition_Plus (
    output wire light_Bar,
    output wire light_Bar_2,
    output wire light_Bar_3
);
    assign {light_Bar, light_Bar_2, light_Bar_3} = 3'b111;
endmodule

module Addition_Equals (
    output wire light_Bar,
    output wire light_Bar_2
);
    assign {light_Bar, light_Bar_2} = 2'b11;
endmodule
