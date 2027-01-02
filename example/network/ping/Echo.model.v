// Echo from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Echo (
    input  wire clk,
    input  wire reset,
    input  wire A,
    input  wire Start,
    output wire Y
);
    wire Shift_Y;
    wire Shift_2_Y;
    wire Shift_3_Y;
    wire Shift_4_Y;
    wire FlipFlopRS_Q;
    wire Shift_5_Y;
    wire Multiplexer_Y;
    wire Or_Y;
    wire SerialAdder_S;
    wire Multiplexer_2_Y;
    wire Nimply_Y;

    Echo_Shift #(.BITS(19), .START(19'b0000000000000000000)) the_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(Start), .Y(Shift_Y));
    Echo_Shift #(.BITS(13), .START(13'b0000000000000)) the_Shift_2 (.clk(clk), .reset(reset), .tick(1'b1), .A(Shift_Y), .Y(Shift_2_Y));
    Echo_Shift #(.BITS(3), .START(3'b000)) the_Shift_3 (.clk(clk), .reset(reset), .tick(1'b1), .A(Shift_2_Y), .Y(Shift_3_Y));
    Echo_Shift #(.BITS(13), .START(13'b0000000000000)) the_Shift_4 (.clk(clk), .reset(reset), .tick(1'b1), .A(Shift_3_Y), .Y(Shift_4_Y));
    Echo_FlipFlopRS #(.START(1'b0)) the_FlipFlopRS (.clk(clk), .reset(reset), .tick(1'b1), .S(Shift_2_Y), .R(Shift_4_Y), .Q(FlipFlopRS_Q));
    Echo_Shift #(.BITS(16), .START(16'b0000000000000000)) the_Shift_5 (.clk(clk), .reset(reset), .tick(1'b1), .A(A), .Y(Shift_5_Y));
    Echo_Multiplexer the_Multiplexer (.A(A), .B(Shift_5_Y), .S(FlipFlopRS_Q), .Y(Multiplexer_Y));
    Echo_Or the_Or (.A(Shift_Y), .B(Shift_3_Y), .Y(Or_Y));
    Echo_SerialAdder #(.START(1'b0)) the_SerialAdder (.clk(clk), .reset(reset), .tick(1'b1), .A(Multiplexer_Y), .B(Or_Y), .S(SerialAdder_S));
    Echo_Multiplexer the_Multiplexer_2 (.A(Shift_5_Y), .B(SerialAdder_S), .S(FlipFlopRS_Q), .Y(Multiplexer_2_Y));
    Echo_Nimply the_Nimply (.A(Multiplexer_2_Y), .B(Shift_Y), .Y(Nimply_Y));
    assign Y = Nimply_Y;
endmodule

module Echo_Shift #(parameter BITS = 0, START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire A,
    output wire Y
);
    reg [BITS-1:0] kept;
    assign Y = kept[0];
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= {A, kept} >> 1;
endmodule

module Echo_FlipFlopRS #(parameter START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire S,
    input  wire R,
    output wire Q
);
    reg kept;
    assign Q = (kept | S) & ~R;
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= Q;
endmodule

module Echo_Multiplexer (
    input  wire A,
    input  wire B,
    input  wire S,
    output wire Y
);
    assign Y = S ? B : A;
endmodule

module Echo_Or (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A | B;
endmodule

module Echo_SerialAdder #(parameter START = 0) (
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

module Echo_Nimply (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & ~B;
endmodule
