// AddingMachine from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module AddingMachine (
    input  wire clk,
    input  wire reset,
    output wire Q,
    output wire light_SevenSegment_A,
    output wire light_SevenSegment_B,
    output wire light_SevenSegment_C,
    output wire light_SevenSegment_D,
    output wire light_SevenSegment_E,
    output wire light_SevenSegment_F,
    output wire light_SevenSegment_G
);
    wire Memory_Q;
    wire Memory_Tap;
    wire BitSequence_Q;
    wire BitSequence_2_Q;
    wire SerialAdder_S;
    wire FlipFlopD_Q;
    wire FlipFlopD_2_Q;
    wire FlipFlopD_3_Q;
    wire FlipFlopD_4_Q;
    wire SerialAdder_B_late;

    AddingMachine_Memory #(.BITS(16), .START(16'b0000000000000000)) the_Memory (.clk(clk), .reset(reset), .tick(1'b1), .D(SerialAdder_S), .W(BitSequence_2_Q), .Q(Memory_Q), .Tap(Memory_Tap));
    AddingMachine_BitSequence #(.BITS(16), .START(16'b0000000001100000)) the_BitSequence (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_Q));
    AddingMachine_BitSequence #(.BITS(128), .START(128'b00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000111100000)) the_BitSequence_2 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_2_Q));
    AddingMachine_late #(.LATE(10), .BITS(10), .START(10'b0000000000)) SerialAdder_B_late_wire (.clk(clk), .reset(reset), .A(Memory_Tap), .Y(SerialAdder_B_late));
    AddingMachine_SerialAdder #(.START(1'b0)) the_SerialAdder (.clk(clk), .reset(reset), .tick(1'b1), .A(BitSequence_Q), .B(SerialAdder_B_late), .S(SerialAdder_S));
    AddingMachine_SevenSegment the_SevenSegment (.B1(FlipFlopD_Q), .B2(FlipFlopD_2_Q), .B4(FlipFlopD_3_Q), .B8(FlipFlopD_4_Q), .light_F(light_SevenSegment_F), .light_G(light_SevenSegment_G), .light_E(light_SevenSegment_E), .light_D(light_SevenSegment_D), .light_A(light_SevenSegment_A), .light_B(light_SevenSegment_B), .light_C(light_SevenSegment_C));
    AddingMachine_FlipFlopD #(.START(1'b0)) the_FlipFlopD (.clk(clk), .reset(reset), .tick(1'b1), .D(FlipFlopD_2_Q), .C(BitSequence_2_Q), .Q(FlipFlopD_Q));
    AddingMachine_FlipFlopD #(.START(1'b0)) the_FlipFlopD_2 (.clk(clk), .reset(reset), .tick(1'b1), .D(FlipFlopD_3_Q), .C(BitSequence_2_Q), .Q(FlipFlopD_2_Q));
    AddingMachine_FlipFlopD #(.START(1'b0)) the_FlipFlopD_3 (.clk(clk), .reset(reset), .tick(1'b1), .D(FlipFlopD_4_Q), .C(BitSequence_2_Q), .Q(FlipFlopD_3_Q));
    AddingMachine_FlipFlopD #(.START(1'b0)) the_FlipFlopD_4 (.clk(clk), .reset(reset), .tick(1'b1), .D(Memory_Q), .C(BitSequence_2_Q), .Q(FlipFlopD_4_Q));
    assign Q = FlipFlopD_Q;
endmodule

module AddingMachine_Memory #(parameter BITS = 0, START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire D,
    input  wire W,
    output wire Q,
    output wire Tap
);
    reg [BITS-1:0] kept;
    assign Q = kept[0];
    assign Tap = kept[10];
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= {(W ? D : kept[0]), kept} >> 1;
endmodule

module AddingMachine_BitSequence #(parameter BITS = 0, START = 0) (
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

module AddingMachine_late #(parameter LATE = 0, BITS = 0, START = 0) (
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

module AddingMachine_SerialAdder #(parameter START = 0) (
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

module AddingMachine_SevenSegment (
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

module AddingMachine_FlipFlopD #(parameter START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire D,
    input  wire C,
    output wire Q
);
    reg kept;
    assign Q = kept;
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= C ? D : kept;
endmodule
