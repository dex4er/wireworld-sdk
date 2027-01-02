// Ticker from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Ticker (
    input  wire clk,
    input  wire reset,
    output wire light_TickerDisplay_2_D0,
    output wire light_TickerDisplay_2_D1,
    output wire light_TickerDisplay_2_D2,
    output wire light_TickerDisplay_2_D3,
    output wire light_TickerDisplay_2_D4,
    output wire light_TickerDisplay_2_D5,
    output wire light_TickerDisplay_2_D6,
    output wire light_TickerDisplay_2_D7,
    output wire light_TickerDisplay_2_D8,
    output wire light_TickerDisplay_2_D9,
    output wire light_TickerDisplay_2_D10,
    output wire light_TickerDisplay_2_D11,
    output wire light_TickerDisplay_2_D12,
    output wire light_TickerDisplay_2_D13,
    output wire light_TickerDisplay_2_D14,
    output wire light_TickerDisplay_3_D0,
    output wire light_TickerDisplay_3_D1,
    output wire light_TickerDisplay_3_D2,
    output wire light_TickerDisplay_3_D3,
    output wire light_TickerDisplay_3_D4,
    output wire light_TickerDisplay_3_D5,
    output wire light_TickerDisplay_3_D6,
    output wire light_TickerDisplay_3_D7,
    output wire light_TickerDisplay_3_D8,
    output wire light_TickerDisplay_3_D9,
    output wire light_TickerDisplay_3_D10,
    output wire light_TickerDisplay_3_D11,
    output wire light_TickerDisplay_3_D12,
    output wire light_TickerDisplay_3_D13,
    output wire light_TickerDisplay_3_D14,
    output wire light_TickerDisplay_4_D0,
    output wire light_TickerDisplay_4_D1,
    output wire light_TickerDisplay_4_D2,
    output wire light_TickerDisplay_4_D3,
    output wire light_TickerDisplay_4_D4,
    output wire light_TickerDisplay_4_D5,
    output wire light_TickerDisplay_4_D6,
    output wire light_TickerDisplay_4_D7,
    output wire light_TickerDisplay_4_D8,
    output wire light_TickerDisplay_4_D9,
    output wire light_TickerDisplay_4_D10,
    output wire light_TickerDisplay_4_D11,
    output wire light_TickerDisplay_4_D12,
    output wire light_TickerDisplay_4_D13,
    output wire light_TickerDisplay_4_D14,
    output wire light_TickerDisplay_5_D0,
    output wire light_TickerDisplay_5_D1,
    output wire light_TickerDisplay_5_D2,
    output wire light_TickerDisplay_5_D3,
    output wire light_TickerDisplay_5_D4,
    output wire light_TickerDisplay_5_D5,
    output wire light_TickerDisplay_5_D6,
    output wire light_TickerDisplay_5_D7,
    output wire light_TickerDisplay_5_D8,
    output wire light_TickerDisplay_5_D9,
    output wire light_TickerDisplay_5_D10,
    output wire light_TickerDisplay_5_D11,
    output wire light_TickerDisplay_5_D12,
    output wire light_TickerDisplay_5_D13,
    output wire light_TickerDisplay_5_D14,
    output wire light_TickerDisplay_6_D0,
    output wire light_TickerDisplay_6_D1,
    output wire light_TickerDisplay_6_D2,
    output wire light_TickerDisplay_6_D3,
    output wire light_TickerDisplay_6_D4,
    output wire light_TickerDisplay_6_D5,
    output wire light_TickerDisplay_6_D6,
    output wire light_TickerDisplay_6_D7,
    output wire light_TickerDisplay_6_D8,
    output wire light_TickerDisplay_6_D9,
    output wire light_TickerDisplay_6_D10,
    output wire light_TickerDisplay_6_D11,
    output wire light_TickerDisplay_6_D12,
    output wire light_TickerDisplay_6_D13,
    output wire light_TickerDisplay_6_D14,
    output wire light_TickerDisplay_D0,
    output wire light_TickerDisplay_D1,
    output wire light_TickerDisplay_D2,
    output wire light_TickerDisplay_D3,
    output wire light_TickerDisplay_D4,
    output wire light_TickerDisplay_D5,
    output wire light_TickerDisplay_D6,
    output wire light_TickerDisplay_D7,
    output wire light_TickerDisplay_D8,
    output wire light_TickerDisplay_D9,
    output wire light_TickerDisplay_D10,
    output wire light_TickerDisplay_D11,
    output wire light_TickerDisplay_D12,
    output wire light_TickerDisplay_D13,
    output wire light_TickerDisplay_D14
);
    wire BitSequence_Q;
    wire TickerDisplay_Y;
    wire TickerDisplay_2_Y;
    wire TickerDisplay_3_Y;
    wire TickerDisplay_4_Y;
    wire TickerDisplay_5_Y;
    wire TickerDisplay_6_Y;

    Ticker_BitSequence #(.BITS(2048), .START(2048'b00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001000)) the_BitSequence (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_Q));
    Ticker_TickerDisplay #(.PLACE(4'd0), .START(15'd0)) the_TickerDisplay (.clk(clk), .reset(reset), .tick(1'b1), .A(BitSequence_Q), .Y(TickerDisplay_Y), .light_D12(light_TickerDisplay_D12), .light_D9(light_TickerDisplay_D9), .light_D6(light_TickerDisplay_D6), .light_D3(light_TickerDisplay_D3), .light_D0(light_TickerDisplay_D0), .light_D13(light_TickerDisplay_D13), .light_D7(light_TickerDisplay_D7), .light_D1(light_TickerDisplay_D1), .light_D4(light_TickerDisplay_D4), .light_D10(light_TickerDisplay_D10), .light_D2(light_TickerDisplay_D2), .light_D5(light_TickerDisplay_D5), .light_D8(light_TickerDisplay_D8), .light_D11(light_TickerDisplay_D11), .light_D14(light_TickerDisplay_D14));
    Ticker_TickerDisplay #(.PLACE(4'd0), .START(15'd0)) the_TickerDisplay_2 (.clk(clk), .reset(reset), .tick(1'b1), .A(TickerDisplay_Y), .Y(TickerDisplay_2_Y), .light_D12(light_TickerDisplay_2_D12), .light_D9(light_TickerDisplay_2_D9), .light_D6(light_TickerDisplay_2_D6), .light_D3(light_TickerDisplay_2_D3), .light_D0(light_TickerDisplay_2_D0), .light_D13(light_TickerDisplay_2_D13), .light_D7(light_TickerDisplay_2_D7), .light_D1(light_TickerDisplay_2_D1), .light_D4(light_TickerDisplay_2_D4), .light_D10(light_TickerDisplay_2_D10), .light_D2(light_TickerDisplay_2_D2), .light_D5(light_TickerDisplay_2_D5), .light_D8(light_TickerDisplay_2_D8), .light_D11(light_TickerDisplay_2_D11), .light_D14(light_TickerDisplay_2_D14));
    Ticker_TickerDisplay #(.PLACE(4'd0), .START(15'd0)) the_TickerDisplay_3 (.clk(clk), .reset(reset), .tick(1'b1), .A(TickerDisplay_2_Y), .Y(TickerDisplay_3_Y), .light_D12(light_TickerDisplay_3_D12), .light_D9(light_TickerDisplay_3_D9), .light_D6(light_TickerDisplay_3_D6), .light_D3(light_TickerDisplay_3_D3), .light_D0(light_TickerDisplay_3_D0), .light_D13(light_TickerDisplay_3_D13), .light_D7(light_TickerDisplay_3_D7), .light_D1(light_TickerDisplay_3_D1), .light_D4(light_TickerDisplay_3_D4), .light_D10(light_TickerDisplay_3_D10), .light_D2(light_TickerDisplay_3_D2), .light_D5(light_TickerDisplay_3_D5), .light_D8(light_TickerDisplay_3_D8), .light_D11(light_TickerDisplay_3_D11), .light_D14(light_TickerDisplay_3_D14));
    Ticker_TickerDisplay #(.PLACE(4'd0), .START(15'd0)) the_TickerDisplay_4 (.clk(clk), .reset(reset), .tick(1'b1), .A(TickerDisplay_3_Y), .Y(TickerDisplay_4_Y), .light_D12(light_TickerDisplay_4_D12), .light_D9(light_TickerDisplay_4_D9), .light_D6(light_TickerDisplay_4_D6), .light_D3(light_TickerDisplay_4_D3), .light_D0(light_TickerDisplay_4_D0), .light_D13(light_TickerDisplay_4_D13), .light_D7(light_TickerDisplay_4_D7), .light_D1(light_TickerDisplay_4_D1), .light_D4(light_TickerDisplay_4_D4), .light_D10(light_TickerDisplay_4_D10), .light_D2(light_TickerDisplay_4_D2), .light_D5(light_TickerDisplay_4_D5), .light_D8(light_TickerDisplay_4_D8), .light_D11(light_TickerDisplay_4_D11), .light_D14(light_TickerDisplay_4_D14));
    Ticker_TickerDisplay #(.PLACE(4'd0), .START(15'd0)) the_TickerDisplay_5 (.clk(clk), .reset(reset), .tick(1'b1), .A(TickerDisplay_4_Y), .Y(TickerDisplay_5_Y), .light_D12(light_TickerDisplay_5_D12), .light_D9(light_TickerDisplay_5_D9), .light_D6(light_TickerDisplay_5_D6), .light_D3(light_TickerDisplay_5_D3), .light_D0(light_TickerDisplay_5_D0), .light_D13(light_TickerDisplay_5_D13), .light_D7(light_TickerDisplay_5_D7), .light_D1(light_TickerDisplay_5_D1), .light_D4(light_TickerDisplay_5_D4), .light_D10(light_TickerDisplay_5_D10), .light_D2(light_TickerDisplay_5_D2), .light_D5(light_TickerDisplay_5_D5), .light_D8(light_TickerDisplay_5_D8), .light_D11(light_TickerDisplay_5_D11), .light_D14(light_TickerDisplay_5_D14));
    Ticker_TickerDisplay #(.PLACE(4'd0), .START(15'd0)) the_TickerDisplay_6 (.clk(clk), .reset(reset), .tick(1'b1), .A(TickerDisplay_5_Y), .Y(TickerDisplay_6_Y), .light_D12(light_TickerDisplay_6_D12), .light_D9(light_TickerDisplay_6_D9), .light_D6(light_TickerDisplay_6_D6), .light_D3(light_TickerDisplay_6_D3), .light_D0(light_TickerDisplay_6_D0), .light_D13(light_TickerDisplay_6_D13), .light_D7(light_TickerDisplay_6_D7), .light_D1(light_TickerDisplay_6_D1), .light_D4(light_TickerDisplay_6_D4), .light_D10(light_TickerDisplay_6_D10), .light_D2(light_TickerDisplay_6_D2), .light_D5(light_TickerDisplay_6_D5), .light_D8(light_TickerDisplay_6_D8), .light_D11(light_TickerDisplay_6_D11), .light_D14(light_TickerDisplay_6_D14));
endmodule

module Ticker_BitSequence #(parameter BITS = 0, START = 0) (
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

module Ticker_TickerDisplay #(parameter PLACE = 0, START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire A,
    output wire Y,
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
    reg [3:0] place;
    reg [14:0] kept;
    wire [14:0] found;
    wire [14:0] now = A ? found : kept;
    assign Y = A;
    assign {light_D14, light_D13, light_D12, light_D11, light_D10, light_D9, light_D8, light_D7, light_D6, light_D5, light_D4, light_D3, light_D2, light_D1, light_D0} = now;
    reg [14:0] word;
    assign found = word;
    always @*
        case (place)
            4'd0: word = 15'b000000000000000;
            4'd1: word = 15'b011101101101011;
            4'd2: word = 15'b111001011001111;
            4'd3: word = 15'b101101111101101;
            4'd4: word = 15'b010010010000010;
            4'd5: word = 15'b111001001001001;
            4'd6: word = 15'b111101101101111;
            4'd7: word = 15'b101101011101111;
            4'd8: word = 15'b101111101101101;
            default: word = 15'd0;
        endcase
    always @(posedge clk)
        if (reset) place <= PLACE;
        else if (tick) place <= place + 4'd1;

    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= now;
endmodule
