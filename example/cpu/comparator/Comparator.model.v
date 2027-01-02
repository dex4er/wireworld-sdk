// Comparator from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Comparator (
    input  wire clk,
    input  wire reset,
    output wire Greater,
    output wire Less,
    output wire Equal,
    output wire light_A_lt_B,
    output wire light_A_eq_B,
    output wire light_A_gt_B
);
    wire Clock_Y;
    wire BitSequence_Q;
    wire BitSequence_2_Q;
    wire SerialComparator_Greater;
    wire SerialComparator_Equal;
    wire FlipFlopD_Q;
    wire FlipFlopD_2_Q;
    wire Nor_Y;
    wire A_gt_B_Y;
    wire A_lt_B_Y;
    wire A_eq_B_Y;

    Comparator_Clock #(.BITS(32), .START(32'b00000000000000000000000000000001)) the_Clock (.clk(clk), .reset(reset), .tick(1'b1), .Y(Clock_Y));
    Comparator_BitSequence #(.BITS(32), .START(32'b00000000000000000000000000001011)) the_BitSequence (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_Q));
    Comparator_BitSequence #(.BITS(128), .START(128'b00000000000000000000000000001011000000000000000000000000000010100000000000000000000000000000110000000000000000000000000000001000)) the_BitSequence_2 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_2_Q));
    Comparator_SerialComparator #(.LARGER(1'b0), .SAME(1'b0)) the_SerialComparator (.clk(clk), .reset(reset), .tick(1'b1), .A(BitSequence_Q), .B(BitSequence_2_Q), .Start(Clock_Y), .Greater(SerialComparator_Greater), .Equal(SerialComparator_Equal));
    Comparator_FlipFlopD #(.START(1'b0)) the_FlipFlopD (.clk(clk), .reset(reset), .tick(1'b1), .D(SerialComparator_Greater), .C(Clock_Y), .Q(FlipFlopD_Q));
    Comparator_FlipFlopD #(.START(1'b0)) the_FlipFlopD_2 (.clk(clk), .reset(reset), .tick(1'b1), .D(SerialComparator_Equal), .C(Clock_Y), .Q(FlipFlopD_2_Q));
    Comparator_Nor the_Nor (.A(FlipFlopD_Q), .B(FlipFlopD_2_Q), .Y(Nor_Y));
    Comparator_Lamp the_A_gt_B (.A(FlipFlopD_Q), .Y(A_gt_B_Y), .light(light_A_gt_B));
    Comparator_Lamp the_A_lt_B (.A(Nor_Y), .Y(A_lt_B_Y), .light(light_A_lt_B));
    Comparator_Lamp the_A_eq_B (.A(FlipFlopD_2_Q), .Y(A_eq_B_Y), .light(light_A_eq_B));
    assign Greater = A_gt_B_Y;
    assign Less = A_lt_B_Y;
    assign Equal = A_eq_B_Y;
endmodule

module Comparator_Clock #(parameter BITS = 0, START = 0) (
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

module Comparator_BitSequence #(parameter BITS = 0, START = 0) (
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

module Comparator_SerialComparator #(parameter LARGER = 0, SAME = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire A,
    input  wire B,
    input  wire Start,
    output wire Greater,
    output wire Equal
);
    reg larger, same;
    wire differ = A ^ B;
    assign Greater = larger & ~same;
    assign Equal = same;
    always @(posedge clk)
        if (reset) larger <= LARGER;
        else if (tick) larger <= differ ? A : larger;
    always @(posedge clk)
        if (reset) same <= SAME;
        else if (tick) same <= ~differ & (same | Start);
endmodule

module Comparator_FlipFlopD #(parameter START = 0) (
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

module Comparator_Nor (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = ~(A | B);
endmodule

module Comparator_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule
