// Sign from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Sign (
    input  wire clk,
    input  wire reset,
    output wire light_CharacterDisplay_2_D0,
    output wire light_CharacterDisplay_2_D1,
    output wire light_CharacterDisplay_2_D2,
    output wire light_CharacterDisplay_2_D3,
    output wire light_CharacterDisplay_2_D4,
    output wire light_CharacterDisplay_2_D5,
    output wire light_CharacterDisplay_2_D6,
    output wire light_CharacterDisplay_2_D7,
    output wire light_CharacterDisplay_2_D8,
    output wire light_CharacterDisplay_2_D9,
    output wire light_CharacterDisplay_2_D10,
    output wire light_CharacterDisplay_2_D11,
    output wire light_CharacterDisplay_2_D12,
    output wire light_CharacterDisplay_2_D13,
    output wire light_CharacterDisplay_2_D14,
    output wire light_CharacterDisplay_3_D0,
    output wire light_CharacterDisplay_3_D1,
    output wire light_CharacterDisplay_3_D2,
    output wire light_CharacterDisplay_3_D3,
    output wire light_CharacterDisplay_3_D4,
    output wire light_CharacterDisplay_3_D5,
    output wire light_CharacterDisplay_3_D6,
    output wire light_CharacterDisplay_3_D7,
    output wire light_CharacterDisplay_3_D8,
    output wire light_CharacterDisplay_3_D9,
    output wire light_CharacterDisplay_3_D10,
    output wire light_CharacterDisplay_3_D11,
    output wire light_CharacterDisplay_3_D12,
    output wire light_CharacterDisplay_3_D13,
    output wire light_CharacterDisplay_3_D14,
    output wire light_CharacterDisplay_4_D0,
    output wire light_CharacterDisplay_4_D1,
    output wire light_CharacterDisplay_4_D2,
    output wire light_CharacterDisplay_4_D3,
    output wire light_CharacterDisplay_4_D4,
    output wire light_CharacterDisplay_4_D5,
    output wire light_CharacterDisplay_4_D6,
    output wire light_CharacterDisplay_4_D7,
    output wire light_CharacterDisplay_4_D8,
    output wire light_CharacterDisplay_4_D9,
    output wire light_CharacterDisplay_4_D10,
    output wire light_CharacterDisplay_4_D11,
    output wire light_CharacterDisplay_4_D12,
    output wire light_CharacterDisplay_4_D13,
    output wire light_CharacterDisplay_4_D14,
    output wire light_CharacterDisplay_5_D0,
    output wire light_CharacterDisplay_5_D1,
    output wire light_CharacterDisplay_5_D2,
    output wire light_CharacterDisplay_5_D3,
    output wire light_CharacterDisplay_5_D4,
    output wire light_CharacterDisplay_5_D5,
    output wire light_CharacterDisplay_5_D6,
    output wire light_CharacterDisplay_5_D7,
    output wire light_CharacterDisplay_5_D8,
    output wire light_CharacterDisplay_5_D9,
    output wire light_CharacterDisplay_5_D10,
    output wire light_CharacterDisplay_5_D11,
    output wire light_CharacterDisplay_5_D12,
    output wire light_CharacterDisplay_5_D13,
    output wire light_CharacterDisplay_5_D14,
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

    Sign_Clock #(.BITS(512), .START(512'b00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000)) the_Clock (.clk(clk), .reset(reset), .tick(1'b1), .Y(Clock_Y));
    Sign_FlipFlopT #(.START(1'b0)) the_FlipFlopT (.clk(clk), .reset(reset), .tick(1'b1), .T(Clock_Y), .Q(FlipFlopT_Q));
    Sign_CharacterDisplay the_CharacterDisplay (.B1(FlipFlopT_Q), .light_D12(light_CharacterDisplay_D12), .light_D9(light_CharacterDisplay_D9), .light_D6(light_CharacterDisplay_D6), .light_D3(light_CharacterDisplay_D3), .light_D0(light_CharacterDisplay_D0), .light_D13(light_CharacterDisplay_D13), .light_D7(light_CharacterDisplay_D7), .light_D1(light_CharacterDisplay_D1), .light_D4(light_CharacterDisplay_D4), .light_D10(light_CharacterDisplay_D10), .light_D2(light_CharacterDisplay_D2), .light_D5(light_CharacterDisplay_D5), .light_D8(light_CharacterDisplay_D8), .light_D11(light_CharacterDisplay_D11), .light_D14(light_CharacterDisplay_D14));
    Sign_CharacterDisplay_ the_CharacterDisplay_2 (.B1(FlipFlopT_Q), .light_D12(light_CharacterDisplay_2_D12), .light_D9(light_CharacterDisplay_2_D9), .light_D6(light_CharacterDisplay_2_D6), .light_D3(light_CharacterDisplay_2_D3), .light_D0(light_CharacterDisplay_2_D0), .light_D13(light_CharacterDisplay_2_D13), .light_D7(light_CharacterDisplay_2_D7), .light_D1(light_CharacterDisplay_2_D1), .light_D4(light_CharacterDisplay_2_D4), .light_D10(light_CharacterDisplay_2_D10), .light_D2(light_CharacterDisplay_2_D2), .light_D5(light_CharacterDisplay_2_D5), .light_D8(light_CharacterDisplay_2_D8), .light_D11(light_CharacterDisplay_2_D11), .light_D14(light_CharacterDisplay_2_D14));
    Sign_CharacterDisplay__ the_CharacterDisplay_3 (.B1(FlipFlopT_Q), .light_D12(light_CharacterDisplay_3_D12), .light_D9(light_CharacterDisplay_3_D9), .light_D6(light_CharacterDisplay_3_D6), .light_D3(light_CharacterDisplay_3_D3), .light_D0(light_CharacterDisplay_3_D0), .light_D13(light_CharacterDisplay_3_D13), .light_D7(light_CharacterDisplay_3_D7), .light_D1(light_CharacterDisplay_3_D1), .light_D4(light_CharacterDisplay_3_D4), .light_D10(light_CharacterDisplay_3_D10), .light_D2(light_CharacterDisplay_3_D2), .light_D5(light_CharacterDisplay_3_D5), .light_D8(light_CharacterDisplay_3_D8), .light_D11(light_CharacterDisplay_3_D11), .light_D14(light_CharacterDisplay_3_D14));
    Sign_CharacterDisplay___ the_CharacterDisplay_4 (.B1(FlipFlopT_Q), .light_D12(light_CharacterDisplay_4_D12), .light_D9(light_CharacterDisplay_4_D9), .light_D6(light_CharacterDisplay_4_D6), .light_D3(light_CharacterDisplay_4_D3), .light_D0(light_CharacterDisplay_4_D0), .light_D13(light_CharacterDisplay_4_D13), .light_D7(light_CharacterDisplay_4_D7), .light_D1(light_CharacterDisplay_4_D1), .light_D4(light_CharacterDisplay_4_D4), .light_D10(light_CharacterDisplay_4_D10), .light_D2(light_CharacterDisplay_4_D2), .light_D5(light_CharacterDisplay_4_D5), .light_D8(light_CharacterDisplay_4_D8), .light_D11(light_CharacterDisplay_4_D11), .light_D14(light_CharacterDisplay_4_D14));
    Sign_CharacterDisplay____ the_CharacterDisplay_5 (.B1(FlipFlopT_Q), .light_D12(light_CharacterDisplay_5_D12), .light_D9(light_CharacterDisplay_5_D9), .light_D6(light_CharacterDisplay_5_D6), .light_D3(light_CharacterDisplay_5_D3), .light_D0(light_CharacterDisplay_5_D0), .light_D13(light_CharacterDisplay_5_D13), .light_D7(light_CharacterDisplay_5_D7), .light_D1(light_CharacterDisplay_5_D1), .light_D4(light_CharacterDisplay_5_D4), .light_D10(light_CharacterDisplay_5_D10), .light_D2(light_CharacterDisplay_5_D2), .light_D5(light_CharacterDisplay_5_D5), .light_D8(light_CharacterDisplay_5_D8), .light_D11(light_CharacterDisplay_5_D11), .light_D14(light_CharacterDisplay_5_D14));
endmodule

module Sign_Clock #(parameter BITS = 0, START = 0) (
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

module Sign_FlipFlopT #(parameter START = 0) (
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

module Sign_CharacterDisplay (
    input  wire B1,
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
        case ({B1})
            1'd0: word = 15'b101101111101101;
            1'd1: word = 15'b101111101101101;
            default: word = 15'd0;
        endcase
endmodule

module Sign_CharacterDisplay_ (
    input  wire B1,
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
        case ({B1})
            1'd0: word = 15'b111001011001111;
            1'd1: word = 15'b111101101101111;
            default: word = 15'd0;
        endcase
endmodule

module Sign_CharacterDisplay__ (
    input  wire B1,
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
        case ({B1})
            1'd0: word = 15'b111001001001001;
            1'd1: word = 15'b101101011101111;
            default: word = 15'd0;
        endcase
endmodule

module Sign_CharacterDisplay___ (
    input  wire B1,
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
        case ({B1})
            1'd0: word = 15'b111001001001001;
            1'd1: word = 15'b111001001001001;
            default: word = 15'd0;
        endcase
endmodule

module Sign_CharacterDisplay____ (
    input  wire B1,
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
        case ({B1})
            1'd0: word = 15'b111101101101111;
            1'd1: word = 15'b011101101101011;
            default: word = 15'd0;
        endcase
endmodule
