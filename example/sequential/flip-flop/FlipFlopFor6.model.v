// FlipFlopFor6 from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.
// The signals that are on the wires at the start take 18 ticks. The ones of the inputs come after them.

module FlipFlopFor6 (
    input  wire clk,
    input  wire reset,
    input  wire S,
    input  wire R,
    output wire Q
);
    wire FlipFlopRS_Q;
    wire FlipFlopRS_S_late;
    wire FlipFlopRS_R_late;

    FlipFlopFor6_late #(.LATE(0), .BITS(17), .START(17'b10000011000000001)) FlipFlopRS_S_late_wire (.clk(clk), .reset(reset), .A(S), .Y(FlipFlopRS_S_late));
    FlipFlopFor6_late #(.LATE(0), .BITS(17), .START(17'b10010000000100000)) FlipFlopRS_R_late_wire (.clk(clk), .reset(reset), .A(R), .Y(FlipFlopRS_R_late));
    FlipFlopFor6_FlipFlopRS #(.START(1'b0)) the_FlipFlopRS (.clk(clk), .reset(reset), .tick(1'b1), .S(FlipFlopRS_S_late), .R(FlipFlopRS_R_late), .Q(FlipFlopRS_Q));
    assign Q = FlipFlopRS_Q;
endmodule

module FlipFlopFor6_late #(parameter LATE = 0, BITS = 0, START = 0) (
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

module FlipFlopFor6_FlipFlopRS #(parameter START = 0) (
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
