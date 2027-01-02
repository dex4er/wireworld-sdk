// Multiplexer from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Multiplexer (
    input  wire clk,
    input  wire reset,
    output wire Y,
    output wire light_0_1_2_3,
    output wire light_Lamp,
    output wire light_Lamp_2,
    output wire light_Lamp_3,
    output wire light_Lamp_4
);
    wire BitSequence_Q;
    wire BitSequence_2_Q;
    wire BitSequence_3_Q;
    wire BitSequence_4_Q;
    wire BitSequence_5_Q;
    wire BitSequence_6_Q;
    wire Multiplexer_Y;
    wire Multiplexer_2_Y;
    wire Multiplexer_3_Y;
    wire Lamp_Y;
    wire Lamp_2_Y;
    wire Lamp_3_Y;
    wire Lamp_4_Y;
    wire _0_1_2_3_Y;

    Multiplexer_BitSequence #(.BITS(32), .START(32'b00000000000000000000000000001111)) the_BitSequence (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_Q));
    Multiplexer_BitSequence #(.BITS(32), .START(32'b00000000000000000000111100001111)) the_BitSequence_2 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_2_Q));
    Multiplexer_BitSequence #(.BITS(32), .START(32'b00000000000011110000111100001111)) the_BitSequence_3 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_3_Q));
    Multiplexer_BitSequence #(.BITS(32), .START(32'b00000000000000001111111111111111)) the_BitSequence_4 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_4_Q));
    Multiplexer_BitSequence #(.BITS(128), .START(128'b11111111111111111111111111111111000000000000000000000000000000001111111111111111111111111111111100000000000000000000000000000000)) the_BitSequence_5 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_5_Q));
    Multiplexer_BitSequence #(.BITS(128), .START(128'b11111111111111111111111111111111111111111111111111111111111111110000000000000000000000000000000000000000000000000000000000000000)) the_BitSequence_6 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_6_Q));
    Multiplexer_Multiplexer the_Multiplexer (.A(Lamp_Y), .B(Lamp_2_Y), .S(BitSequence_5_Q), .Y(Multiplexer_Y));
    Multiplexer_Multiplexer the_Multiplexer_2 (.A(Lamp_3_Y), .B(Lamp_4_Y), .S(BitSequence_5_Q), .Y(Multiplexer_2_Y));
    Multiplexer_Multiplexer the_Multiplexer_3 (.A(Multiplexer_Y), .B(Multiplexer_2_Y), .S(BitSequence_6_Q), .Y(Multiplexer_3_Y));
    Multiplexer_Lamp the_Lamp (.A(BitSequence_Q), .Y(Lamp_Y), .light(light_Lamp));
    Multiplexer_Lamp the_Lamp_2 (.A(BitSequence_2_Q), .Y(Lamp_2_Y), .light(light_Lamp_2));
    Multiplexer_Lamp the_Lamp_3 (.A(BitSequence_3_Q), .Y(Lamp_3_Y), .light(light_Lamp_3));
    Multiplexer_Lamp the_Lamp_4 (.A(BitSequence_4_Q), .Y(Lamp_4_Y), .light(light_Lamp_4));
    Multiplexer_Lamp the_0_1_2_3 (.A(Multiplexer_3_Y), .Y(_0_1_2_3_Y), .light(light_0_1_2_3));
    assign Y = _0_1_2_3_Y;
endmodule

module Multiplexer_BitSequence #(parameter BITS = 0, START = 0) (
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

module Multiplexer_Multiplexer (
    input  wire A,
    input  wire B,
    input  wire S,
    output wire Y
);
    assign Y = S ? B : A;
endmodule

module Multiplexer_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule
