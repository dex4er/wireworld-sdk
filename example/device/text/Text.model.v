// Text from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Text (
    input  wire clk,
    input  wire reset,
    output wire light_CharacterDisplay_D0,
    output wire light_CharacterDisplay_D1,
    output wire light_CharacterDisplay_D2,
    output wire light_CharacterDisplay_D3,
    output wire light_CharacterDisplay_D4,
    output wire light_CharacterDisplay_D5,
    output wire light_CharacterDisplay_D6,
    output wire light_CharacterDisplay_D7,
    output wire light_CharacterDisplay_D8,
    output wire light_CharacterDisplay_D9,
    output wire light_CharacterDisplay_D10,
    output wire light_CharacterDisplay_D11,
    output wire light_CharacterDisplay_D12,
    output wire light_CharacterDisplay_D13,
    output wire light_CharacterDisplay_D14
);
    wire Clock_Y;
    wire FlipFlopT_Q;
    wire And_Y;
    wire FlipFlopT_2_Q;
    wire And_2_Y;
    wire FlipFlopT_3_Q;
    wire And_3_Y;
    wire FlipFlopT_4_Q;

    Text_Clock #(.BITS(256), .START(256'b0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000010000)) the_Clock (.clk(clk), .reset(reset), .tick(1'b1), .Y(Clock_Y));
    Text_CharacterDisplay the_CharacterDisplay (.B1(FlipFlopT_Q), .B2(FlipFlopT_2_Q), .B4(FlipFlopT_3_Q), .B8(FlipFlopT_4_Q), .light_D12(light_CharacterDisplay_D12), .light_D9(light_CharacterDisplay_D9), .light_D6(light_CharacterDisplay_D6), .light_D3(light_CharacterDisplay_D3), .light_D0(light_CharacterDisplay_D0), .light_D13(light_CharacterDisplay_D13), .light_D7(light_CharacterDisplay_D7), .light_D1(light_CharacterDisplay_D1), .light_D4(light_CharacterDisplay_D4), .light_D10(light_CharacterDisplay_D10), .light_D2(light_CharacterDisplay_D2), .light_D5(light_CharacterDisplay_D5), .light_D8(light_CharacterDisplay_D8), .light_D11(light_CharacterDisplay_D11), .light_D14(light_CharacterDisplay_D14));
    Text_FlipFlopT #(.START(1'b0)) the_FlipFlopT (.clk(clk), .reset(reset), .tick(1'b1), .T(Clock_Y), .Q(FlipFlopT_Q));
    Text_And the_And (.A(Clock_Y), .B(FlipFlopT_Q), .Y(And_Y));
    Text_FlipFlopT #(.START(1'b0)) the_FlipFlopT_2 (.clk(clk), .reset(reset), .tick(1'b1), .T(And_Y), .Q(FlipFlopT_2_Q));
    Text_And the_And_2 (.A(And_Y), .B(FlipFlopT_2_Q), .Y(And_2_Y));
    Text_FlipFlopT #(.START(1'b0)) the_FlipFlopT_3 (.clk(clk), .reset(reset), .tick(1'b1), .T(And_2_Y), .Q(FlipFlopT_3_Q));
    Text_And the_And_3 (.A(And_2_Y), .B(FlipFlopT_3_Q), .Y(And_3_Y));
    Text_FlipFlopT #(.START(1'b0)) the_FlipFlopT_4 (.clk(clk), .reset(reset), .tick(1'b1), .T(And_3_Y), .Q(FlipFlopT_4_Q));
endmodule

module Text_Clock #(parameter BITS = 0, START = 0) (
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

module Text_CharacterDisplay (
    input  wire B1,
    input  wire B2,
    input  wire B4,
    input  wire B8,
    output wire light_D12,
    output wire light_D9,
    output wire light_D6,
    output wire light_D3,
    output wire light_D0,
    output wire light_D13,
    output wire light_D7,
    output wire light_D1,
    output wire light_D4,
    output wire light_D10,
    output wire light_D2,
    output wire light_D5,
    output wire light_D8,
    output wire light_D11,
    output wire light_D14
);
    reg [14:0] word;
    assign {light_D14, light_D13, light_D12, light_D11, light_D10, light_D9, light_D8, light_D7, light_D6, light_D5, light_D4, light_D3, light_D2, light_D1, light_D0} = word;
    always @*
        case ({B8, B4, B2, B1})
            4'd0: word = 15'b101101111101101;
            4'd1: word = 15'b111001011001111;
            4'd2: word = 15'b111001001001001;
            4'd3: word = 15'b111001001001001;
            4'd4: word = 15'b111101101101111;
            4'd5: word = 15'b000000000000000;
            4'd6: word = 15'b101111101101101;
            4'd7: word = 15'b010010010000010;
            4'd8: word = 15'b101101011101111;
            4'd9: word = 15'b111001011001111;
            4'd10: word = 15'b101111101101101;
            4'd11: word = 15'b111101101101111;
            4'd12: word = 15'b101101011101111;
            4'd13: word = 15'b111001001001001;
            4'd14: word = 15'b011101101101011;
            4'd15: word = 15'b000000000000000;
            default: word = 15'd0;
        endcase
endmodule

module Text_FlipFlopT #(parameter START = 0) (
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

module Text_And (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & B;
endmodule
