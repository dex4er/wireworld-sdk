// Counter from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Counter (
    input  wire clk,
    input  wire reset,
    output wire Q0,
    output wire Q1,
    output wire Q2,
    output wire Q3,
    output wire Q4,
    output wire Q5,
    output wire Q6,
    output wire Q7,
    output wire light_1,
    output wire light_2,
    output wire light_4,
    output wire light_8,
    output wire light_16,
    output wire light_32,
    output wire light_64,
    output wire light_128
);
    wire Clock_Y;
    wire FlipFlopT_Q;
    wire And_Y;
    wire _1_Y;
    wire FlipFlopT_2_Q;
    wire And_2_Y;
    wire _2_Y;
    wire FlipFlopT_3_Q;
    wire And_3_Y;
    wire _4_Y;
    wire FlipFlopT_4_Q;
    wire And_4_Y;
    wire _8_Y;
    wire FlipFlopT_5_Q;
    wire And_5_Y;
    wire _16_Y;
    wire FlipFlopT_6_Q;
    wire And_6_Y;
    wire _32_Y;
    wire FlipFlopT_7_Q;
    wire And_7_Y;
    wire _64_Y;
    wire FlipFlopT_8_Q;
    wire _128_Y;
    wire Clock_Y_raw;
    // For what works only once in 44 ticks.
    reg [5:0] turn_44;
    wire tick_44 = turn_44 == 0;
    always @(posedge clk) turn_44 <= reset ? 6'd0 : turn_44 == 6'd43 ? 6'd0 : turn_44 + 1'b1;

    assign Clock_Y = Clock_Y_raw && tick_44;
    Counter_Clock the_Clock (.Y(Clock_Y_raw));
    Counter_FlipFlopT #(.START(1'b0)) the_FlipFlopT (.clk(clk), .reset(reset), .tick(1'b1), .T(Clock_Y), .Q(FlipFlopT_Q));
    Counter_And the_And (.A(Clock_Y), .B(FlipFlopT_Q), .Y(And_Y));
    Counter_Lamp the_1 (.A(FlipFlopT_Q), .Y(_1_Y), .light(light_1));
    Counter_FlipFlopT #(.START(1'b0)) the_FlipFlopT_2 (.clk(clk), .reset(reset), .tick(1'b1), .T(And_Y), .Q(FlipFlopT_2_Q));
    Counter_And the_And_2 (.A(And_Y), .B(FlipFlopT_2_Q), .Y(And_2_Y));
    Counter_Lamp the_2 (.A(FlipFlopT_2_Q), .Y(_2_Y), .light(light_2));
    Counter_FlipFlopT #(.START(1'b0)) the_FlipFlopT_3 (.clk(clk), .reset(reset), .tick(1'b1), .T(And_2_Y), .Q(FlipFlopT_3_Q));
    Counter_And the_And_3 (.A(And_2_Y), .B(FlipFlopT_3_Q), .Y(And_3_Y));
    Counter_Lamp the_4 (.A(FlipFlopT_3_Q), .Y(_4_Y), .light(light_4));
    Counter_FlipFlopT #(.START(1'b0)) the_FlipFlopT_4 (.clk(clk), .reset(reset), .tick(1'b1), .T(And_3_Y), .Q(FlipFlopT_4_Q));
    Counter_And the_And_4 (.A(And_3_Y), .B(FlipFlopT_4_Q), .Y(And_4_Y));
    Counter_Lamp the_8 (.A(FlipFlopT_4_Q), .Y(_8_Y), .light(light_8));
    Counter_FlipFlopT #(.START(1'b0)) the_FlipFlopT_5 (.clk(clk), .reset(reset), .tick(1'b1), .T(And_4_Y), .Q(FlipFlopT_5_Q));
    Counter_And the_And_5 (.A(And_4_Y), .B(FlipFlopT_5_Q), .Y(And_5_Y));
    Counter_Lamp the_16 (.A(FlipFlopT_5_Q), .Y(_16_Y), .light(light_16));
    Counter_FlipFlopT #(.START(1'b0)) the_FlipFlopT_6 (.clk(clk), .reset(reset), .tick(1'b1), .T(And_5_Y), .Q(FlipFlopT_6_Q));
    Counter_And the_And_6 (.A(And_5_Y), .B(FlipFlopT_6_Q), .Y(And_6_Y));
    Counter_Lamp the_32 (.A(FlipFlopT_6_Q), .Y(_32_Y), .light(light_32));
    Counter_FlipFlopT #(.START(1'b0)) the_FlipFlopT_7 (.clk(clk), .reset(reset), .tick(1'b1), .T(And_6_Y), .Q(FlipFlopT_7_Q));
    Counter_And the_And_7 (.A(And_6_Y), .B(FlipFlopT_7_Q), .Y(And_7_Y));
    Counter_Lamp the_64 (.A(FlipFlopT_7_Q), .Y(_64_Y), .light(light_64));
    Counter_FlipFlopT #(.START(1'b0)) the_FlipFlopT_8 (.clk(clk), .reset(reset), .tick(1'b1), .T(And_7_Y), .Q(FlipFlopT_8_Q));
    Counter_Lamp the_128 (.A(FlipFlopT_8_Q), .Y(_128_Y), .light(light_128));
    assign Q0 = _1_Y;
    assign Q1 = _2_Y;
    assign Q2 = _4_Y;
    assign Q3 = _8_Y;
    assign Q4 = _16_Y;
    assign Q5 = _32_Y;
    assign Q6 = _64_Y;
    assign Q7 = _128_Y;
endmodule

module Counter_Clock (
    output wire Y
);
    assign Y = 1'b1;
endmodule

module Counter_FlipFlopT #(parameter START = 0) (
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

module Counter_And (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & B;
endmodule

module Counter_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule
