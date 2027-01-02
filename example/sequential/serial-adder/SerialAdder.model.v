// SerialAdder from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module SerialAdder (
    input  wire clk,
    input  wire reset,
    output wire S,
    output wire light_A,
    output wire light_B,
    output wire light_CARRY,
    output wire light_S
);
    wire Clock_Y;
    wire BitSequence_Q;
    wire BitSequence_Tap;
    wire BitSequence_2_Q;
    wire BitSequence_2_Tap;
    wire Adder_First_Xor_Y;
    wire Adder_First_And_Y;
    wire Adder_Second_Xor_Y;
    wire Adder_Second_And_Y;
    wire Adder_Or_Y;
    wire Adder_FlipFlopD_Q;
    wire Adder_And_Y;
    wire A_Y;
    wire B_Y;
    wire CARRY_Y;
    wire S_Y;
    wire Clock_Y_raw;
    wire BitSequence_Q_raw;
    wire BitSequence_Tap_raw;
    wire BitSequence_2_Q_raw;
    wire BitSequence_2_Tap_raw;
    wire Adder_And_B_late;
    wire A__now;
    wire B__now;
    wire CARRY__now;
    wire S__now;
    // For what works only once in 18 ticks.
    reg [4:0] turn_18;
    wire tick_18 = turn_18 == 0;
    always @(posedge clk) turn_18 <= reset ? 5'd0 : turn_18 == 5'd17 ? 5'd0 : turn_18 + 1'b1;

    assign Clock_Y = Clock_Y_raw && tick_18;
    SerialAdder_Clock the_Clock (.Y(Clock_Y_raw));
    assign BitSequence_Q = BitSequence_Q_raw && tick_18;
    assign BitSequence_Tap = BitSequence_Tap_raw && tick_18;
    SerialAdder_BitSequence #(.BITS(5), .START(5'b01011)) the_BitSequence (.clk(clk), .reset(reset), .tick(tick_18), .Q(BitSequence_Q_raw), .Tap(BitSequence_Tap_raw));
    assign BitSequence_2_Q = BitSequence_2_Q_raw && tick_18;
    assign BitSequence_2_Tap = BitSequence_2_Tap_raw && tick_18;
    SerialAdder_BitSequence_ #(.BITS(5), .START(5'b01110)) the_BitSequence_2 (.clk(clk), .reset(reset), .tick(tick_18), .Q(BitSequence_2_Q_raw), .Tap(BitSequence_2_Tap_raw));
    SerialAdder_Xor the_Adder_First_Xor (.A(BitSequence_Q), .B(BitSequence_2_Q), .Y(Adder_First_Xor_Y));
    SerialAdder_And the_Adder_First_And (.A(BitSequence_Q), .B(BitSequence_2_Q), .Y(Adder_First_And_Y));
    SerialAdder_Xor the_Adder_Second_Xor (.A(Adder_And_Y), .B(Adder_First_Xor_Y), .Y(Adder_Second_Xor_Y));
    SerialAdder_And the_Adder_Second_And (.A(Adder_And_Y), .B(Adder_First_Xor_Y), .Y(Adder_Second_And_Y));
    SerialAdder_Or the_Adder_Or (.A(Adder_Second_And_Y), .B(Adder_First_And_Y), .Y(Adder_Or_Y));
    SerialAdder_FlipFlopD #(.START(1'b0)) the_Adder_FlipFlopD (.clk(clk), .reset(reset), .tick(1'b1), .D(Adder_Or_Y), .C(Clock_Y), .Q(Adder_FlipFlopD_Q));
    SerialAdder_late #(.LATE(17), .BITS(17), .START(17'b00000000000000000)) Adder_And_B_late_wire (.clk(clk), .reset(reset), .A(Adder_FlipFlopD_Q), .Y(Adder_And_B_late));
    SerialAdder_And the_Adder_And (.A(Clock_Y), .B(Adder_And_B_late), .Y(Adder_And_Y));
    SerialAdder_hold #(.TICKS(18)) light_A_hold (.clk(clk), .reset(reset), .A(A__now), .Y(light_A));
    SerialAdder_Lamp the_A (.A(BitSequence_Tap), .Y(A_Y), .light(A__now));
    SerialAdder_hold #(.TICKS(18)) light_B_hold (.clk(clk), .reset(reset), .A(B__now), .Y(light_B));
    SerialAdder_Lamp the_B (.A(BitSequence_2_Tap), .Y(B_Y), .light(B__now));
    SerialAdder_hold #(.TICKS(18)) light_CARRY_hold (.clk(clk), .reset(reset), .A(CARRY__now), .Y(light_CARRY));
    SerialAdder_Lamp the_CARRY (.A(Adder_And_Y), .Y(CARRY_Y), .light(CARRY__now));
    SerialAdder_hold #(.TICKS(18)) light_S_hold (.clk(clk), .reset(reset), .A(S__now), .Y(light_S));
    SerialAdder_Lamp the_S (.A(Adder_Second_Xor_Y), .Y(S_Y), .light(S__now));
    assign S = Adder_Second_Xor_Y;
endmodule

module SerialAdder_Clock (
    output wire Y
);
    assign Y = 1'b1;
endmodule

module SerialAdder_BitSequence #(parameter BITS = 0, START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    output wire Q,
    output wire Tap
);
    reg [BITS-1:0] kept;
    assign Q = kept[0];
    assign Tap = kept[0];
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= {kept[0], kept} >> 1;
endmodule

module SerialAdder_BitSequence_ #(parameter BITS = 0, START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    output wire Q,
    output wire Tap
);
    reg [BITS-1:0] kept;
    assign Q = kept[0];
    assign Tap = kept[4];
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= {kept[0], kept} >> 1;
endmodule

module SerialAdder_Xor (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A ^ B;
endmodule

module SerialAdder_And (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & B;
endmodule

module SerialAdder_Or (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A | B;
endmodule

module SerialAdder_FlipFlopD #(parameter START = 0) (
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

module SerialAdder_late #(parameter LATE = 0, BITS = 0, START = 0) (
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

module SerialAdder_hold #(parameter TICKS = 0) (
    input  wire clk,
    input  wire reset,
    input  wire A,
    output wire Y
);
    reg [$clog2(TICKS)-1:0] left;
    assign Y = A | left != 0;

    always @(posedge clk)
        if (reset) left <= 0;
        else if (A) left <= TICKS - 1;
        else if (left != 0) left <= left - 1'b1;
endmodule

module SerialAdder_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule
