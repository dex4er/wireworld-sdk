// UdpEcho from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module UdpEcho (
    input  wire clk,
    input  wire reset,
    output wire Reply
);
    wire BitSequence_Q;
    wire Clock_Y;
    wire Echo_SwapAddresses_Shift_Y;
    wire Echo_SwapAddresses_Xor_Y;
    wire Echo_SwapAddresses_FlipFlopRS_Q;
    wire Echo_SwapAddresses_And_Y;
    wire Echo_SwapAddresses_Shift_2_Y;
    wire Echo_SwapAddresses_Or_Y;
    wire Echo_SwapAddresses_Xor_2_Y;
    wire Echo_SwapPorts_Shift_Y;
    wire Echo_SwapPorts_Xor_Y;
    wire Echo_SwapPorts_FlipFlopRS_Q;
    wire Echo_SwapPorts_And_Y;
    wire Echo_SwapPorts_Shift_2_Y;
    wire Echo_SwapPorts_Or_Y;
    wire Echo_SwapPorts_Xor_2_Y;
    wire Echo_Shift_Y;
    wire Echo_Shift_2_Y;
    wire Echo_Shift_3_Y;
    wire Echo_Shift_4_Y;

    UdpEcho_BitSequence #(.BITS(288), .START(288'b000000000000000000000000011011110110110001101100011001010100100010101010001010110000110100000000000001110000000001000000100111000000001000000000000001110000101000000001000000000000011100001010101111000110011000010001010000000000000000000000000000000000000000100001000000000000000001000101)) the_BitSequence (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_Q));
    UdpEcho_Clock #(.BITS(288), .START(288'b000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001)) the_Clock (.clk(clk), .reset(reset), .tick(1'b1), .Y(Clock_Y));
    UdpEcho_Shift #(.BITS(32), .START(32'b00000000000000000000000000000000)) the_Echo_SwapAddresses_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(BitSequence_Q), .Y(Echo_SwapAddresses_Shift_Y));
    UdpEcho_Xor the_Echo_SwapAddresses_Xor (.A(Echo_SwapAddresses_Shift_Y), .B(BitSequence_Q), .Y(Echo_SwapAddresses_Xor_Y));
    UdpEcho_FlipFlopRS #(.START(1'b0)) the_Echo_SwapAddresses_FlipFlopRS (.clk(clk), .reset(reset), .tick(1'b1), .S(Echo_Shift_Y), .R(Echo_Shift_2_Y), .Q(Echo_SwapAddresses_FlipFlopRS_Q));
    UdpEcho_And the_Echo_SwapAddresses_And (.A(Echo_SwapAddresses_Xor_Y), .B(Echo_SwapAddresses_FlipFlopRS_Q), .Y(Echo_SwapAddresses_And_Y));
    UdpEcho_Shift #(.BITS(32), .START(32'b00000000000000000000000000000000)) the_Echo_SwapAddresses_Shift_2 (.clk(clk), .reset(reset), .tick(1'b1), .A(Echo_SwapAddresses_And_Y), .Y(Echo_SwapAddresses_Shift_2_Y));
    UdpEcho_Or the_Echo_SwapAddresses_Or (.A(Echo_SwapAddresses_Shift_2_Y), .B(Echo_SwapAddresses_And_Y), .Y(Echo_SwapAddresses_Or_Y));
    UdpEcho_Xor the_Echo_SwapAddresses_Xor_2 (.A(Echo_SwapAddresses_Or_Y), .B(Echo_SwapAddresses_Shift_Y), .Y(Echo_SwapAddresses_Xor_2_Y));
    UdpEcho_Shift #(.BITS(16), .START(16'b0000000000000000)) the_Echo_SwapPorts_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(Echo_SwapAddresses_Xor_2_Y), .Y(Echo_SwapPorts_Shift_Y));
    UdpEcho_Xor the_Echo_SwapPorts_Xor (.A(Echo_SwapPorts_Shift_Y), .B(Echo_SwapAddresses_Xor_2_Y), .Y(Echo_SwapPorts_Xor_Y));
    UdpEcho_FlipFlopRS #(.START(1'b0)) the_Echo_SwapPorts_FlipFlopRS (.clk(clk), .reset(reset), .tick(1'b1), .S(Echo_Shift_3_Y), .R(Echo_Shift_4_Y), .Q(Echo_SwapPorts_FlipFlopRS_Q));
    UdpEcho_And the_Echo_SwapPorts_And (.A(Echo_SwapPorts_FlipFlopRS_Q), .B(Echo_SwapPorts_Xor_Y), .Y(Echo_SwapPorts_And_Y));
    UdpEcho_Shift #(.BITS(16), .START(16'b0000000000000000)) the_Echo_SwapPorts_Shift_2 (.clk(clk), .reset(reset), .tick(1'b1), .A(Echo_SwapPorts_And_Y), .Y(Echo_SwapPorts_Shift_2_Y));
    UdpEcho_Or the_Echo_SwapPorts_Or (.A(Echo_SwapPorts_Shift_2_Y), .B(Echo_SwapPorts_And_Y), .Y(Echo_SwapPorts_Or_Y));
    UdpEcho_Xor the_Echo_SwapPorts_Xor_2 (.A(Echo_SwapPorts_Or_Y), .B(Echo_SwapPorts_Shift_Y), .Y(Echo_SwapPorts_Xor_2_Y));
    UdpEcho_Shift #(.BITS(128), .START(128'b00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000)) the_Echo_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(Clock_Y), .Y(Echo_Shift_Y));
    UdpEcho_Shift #(.BITS(32), .START(32'b00000000000000000000000000000000)) the_Echo_Shift_2 (.clk(clk), .reset(reset), .tick(1'b1), .A(Echo_Shift_Y), .Y(Echo_Shift_2_Y));
    UdpEcho_Shift #(.BITS(48), .START(48'b000000000000000000000000000000000000000000000000)) the_Echo_Shift_3 (.clk(clk), .reset(reset), .tick(1'b1), .A(Echo_Shift_2_Y), .Y(Echo_Shift_3_Y));
    UdpEcho_Shift #(.BITS(16), .START(16'b0000000000000000)) the_Echo_Shift_4 (.clk(clk), .reset(reset), .tick(1'b1), .A(Echo_Shift_3_Y), .Y(Echo_Shift_4_Y));
    assign Reply = Echo_SwapPorts_Xor_2_Y;
endmodule

module UdpEcho_BitSequence #(parameter BITS = 0, START = 0) (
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

module UdpEcho_Clock #(parameter BITS = 0, START = 0) (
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

module UdpEcho_Shift #(parameter BITS = 0, START = 0) (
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

module UdpEcho_Xor (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A ^ B;
endmodule

module UdpEcho_FlipFlopRS #(parameter START = 0) (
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

module UdpEcho_And (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & B;
endmodule

module UdpEcho_Or (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A | B;
endmodule
