// Ram from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Ram (
    input  wire clk,
    input  wire reset,
    output wire Q,
    output wire light_READ,
    output wire light_WRITE
);
    wire Cells_Decoder_Y0;
    wire Cells_Decoder_Y1;
    wire Cells_Decoder_Y2;
    wire Cells_Decoder_Y3;
    wire Cells_Memory_Q;
    wire Cells_Memory_2_Q;
    wire Cells_Memory_3_Q;
    wire Cells_Memory_4_Q;
    wire Cells_Delay_Y;
    wire Cells_Delay_2_Y;
    wire Cells_Demultiplexer_Y;
    wire Cells_Demultiplexer_Z;
    wire Cells_Multiplexer_Y;
    wire Cells_Multiplexer_2_Y;
    wire Cells_Multiplexer_3_Y;
    wire BitSequence_Q;
    wire BitSequence_2_Q;
    wire BitSequence_3_Q;
    wire BitSequence_4_Q;
    wire WRITE_Y;
    wire READ_Y;

    Ram_Decoder the_Cells_Decoder (.A0(BitSequence_2_Q), .A1(BitSequence_Q), .E(WRITE_Y), .Y0(Cells_Decoder_Y0), .Y1(Cells_Decoder_Y1), .Y2(Cells_Decoder_Y2), .Y3(Cells_Decoder_Y3));
    Ram_Memory #(.BITS(4), .START(4'b0000)) the_Cells_Memory (.clk(clk), .reset(reset), .tick(1'b1), .D(BitSequence_4_Q), .W(Cells_Decoder_Y0), .Q(Cells_Memory_Q));
    Ram_Memory #(.BITS(4), .START(4'b0000)) the_Cells_Memory_2 (.clk(clk), .reset(reset), .tick(1'b1), .D(BitSequence_4_Q), .W(Cells_Decoder_Y1), .Q(Cells_Memory_2_Q));
    Ram_Memory #(.BITS(4), .START(4'b0000)) the_Cells_Memory_3 (.clk(clk), .reset(reset), .tick(1'b1), .D(BitSequence_4_Q), .W(Cells_Decoder_Y2), .Q(Cells_Memory_3_Q));
    Ram_Memory #(.BITS(4), .START(4'b0000)) the_Cells_Memory_4 (.clk(clk), .reset(reset), .tick(1'b1), .D(BitSequence_4_Q), .W(Cells_Decoder_Y3), .Q(Cells_Memory_4_Q));
    Ram_Delay the_Cells_Delay (.A(BitSequence_Q), .Y(Cells_Delay_Y));
    Ram_Delay the_Cells_Delay_2 (.A(BitSequence_2_Q), .Y(Cells_Delay_2_Y));
    Ram_Demultiplexer the_Cells_Demultiplexer (.A(Cells_Delay_Y), .S(Cells_Delay_2_Y), .Y(Cells_Demultiplexer_Y), .Z(Cells_Demultiplexer_Z));
    Ram_Multiplexer the_Cells_Multiplexer (.A(Cells_Memory_Q), .B(Cells_Memory_2_Q), .S(Cells_Delay_2_Y), .Y(Cells_Multiplexer_Y));
    Ram_Multiplexer the_Cells_Multiplexer_2 (.A(Cells_Multiplexer_Y), .B(Cells_Memory_3_Q), .S(Cells_Demultiplexer_Y), .Y(Cells_Multiplexer_2_Y));
    Ram_Multiplexer the_Cells_Multiplexer_3 (.A(Cells_Multiplexer_2_Y), .B(Cells_Memory_4_Q), .S(Cells_Demultiplexer_Z), .Y(Cells_Multiplexer_3_Y));
    Ram_BitSequence #(.BITS(32), .START(32'b11110000000011111111111100000000)) the_BitSequence (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_Q));
    Ram_BitSequence #(.BITS(32), .START(32'b00000000111111111111000011110000)) the_BitSequence_2 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_2_Q));
    Ram_BitSequence #(.BITS(32), .START(32'b00000000000000001111111111111111)) the_BitSequence_3 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_3_Q));
    Ram_BitSequence #(.BITS(32), .START(32'b00000000000000000011110010010101)) the_BitSequence_4 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_4_Q));
    Ram_Lamp the_WRITE (.A(BitSequence_3_Q), .Y(WRITE_Y), .light(light_WRITE));
    Ram_Lamp the_READ (.A(Cells_Multiplexer_3_Y), .Y(READ_Y), .light(light_READ));
    assign Q = READ_Y;
endmodule

module Ram_Decoder (
    input  wire A0,
    input  wire A1,
    input  wire E,
    output wire Y0,
    output wire Y1,
    output wire Y2,
    output wire Y3
);
    assign {Y3, Y2, Y1, Y0} = {3'b000, E} << {A1, A0};
endmodule

module Ram_Memory #(parameter BITS = 0, START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire D,
    input  wire W,
    output wire Q
);
    reg [BITS-1:0] kept;
    assign Q = kept[0];
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= {(W ? D : kept[0]), kept} >> 1;
endmodule

module Ram_Delay (
    input  wire A,
    output wire Y
);
    wire [1:0] Y_for = 2'b10;
    assign Y = Y_for[{A}];
endmodule

module Ram_Demultiplexer (
    input  wire A,
    input  wire S,
    output wire Y,
    output wire Z
);
    assign Y = A & ~S;
    assign Z = A & S;
endmodule

module Ram_Multiplexer (
    input  wire A,
    input  wire B,
    input  wire S,
    output wire Y
);
    assign Y = S ? B : A;
endmodule

module Ram_BitSequence #(parameter BITS = 0, START = 0) (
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

module Ram_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule
