// Program from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Program (
    input  wire clk,
    input  wire reset,
    output wire Q3,
    output wire Q2,
    output wire Q1,
    output wire Q0,
    output wire light_A0,
    output wire light_A1,
    output wire light_A2,
    output wire light_A3,
    output wire light_B0,
    output wire light_B1,
    output wire light_B2,
    output wire light_B3,
    output wire light_D0,
    output wire light_D1,
    output wire light_D2,
    output wire light_D3,
    output wire light_JMP,
    output wire light_P0,
    output wire light_P1,
    output wire light_P2,
    output wire light_WA,
    output wire light_WB
);
    wire Clock_Y;
    wire Counter_Q0;
    wire Counter_Q1;
    wire Counter_Q2;
    wire Counter_Carry;
    wire Delay_Y;
    wire Delay_2_Y;
    wire Rom_Q0;
    wire Rom_Q1;
    wire Rom_Q2;
    wire Rom_Q3;
    wire Rom_Q4;
    wire Rom_Q5;
    wire Rom_Q6;
    wire Shift_Y;
    wire And_Y;
    wire Register_Q0;
    wire Register_Q1;
    wire Register_Q2;
    wire Register_Q3;
    wire Register_2_Q0;
    wire Register_2_Q1;
    wire Register_2_Q2;
    wire Register_2_Q3;
    wire P0_Y;
    wire P1_Y;
    wire P2_Y;
    wire D0_Y;
    wire D1_Y;
    wire D2_Y;
    wire D3_Y;
    wire WA_Y;
    wire WB_Y;
    wire JMP_Y;
    wire A3_Y;
    wire A2_Y;
    wire A1_Y;
    wire A0_Y;
    wire B3_Y;
    wire B2_Y;
    wire B1_Y;
    wire B0_Y;
    wire Delay_A_late;
    wire Delay_2_A_late;
    wire And_A_late;
    wire P2_A_late;

    Program_Clock #(.BITS(192), .START(192'b000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000010000000)) the_Clock (.clk(clk), .reset(reset), .tick(1'b1), .Y(Clock_Y));
    Program_Counter #(.START(3'd0), .OVER(1'b0)) the_Counter (.clk(clk), .reset(reset), .tick(1'b1), .C(Clock_Y), .R(And_Y), .Q0(Counter_Q0), .Q1(Counter_Q1), .Q2(Counter_Q2), .Carry(Counter_Carry));
    Program_late #(.LATE(50), .BITS(50), .START(50'b00000000000000000000000000000000000000000000000000)) Delay_A_late_wire (.clk(clk), .reset(reset), .A(Counter_Q0), .Y(Delay_A_late));
    Program_Delay the_Delay (.A(Delay_A_late), .Y(Delay_Y));
    Program_late #(.LATE(50), .BITS(50), .START(50'b00000000000000000000000000000000000000000000000000)) Delay_2_A_late_wire (.clk(clk), .reset(reset), .A(Counter_Q1), .Y(Delay_2_A_late));
    Program_Delay the_Delay_2 (.A(Delay_2_A_late), .Y(Delay_2_Y));
    Program_Rom #(.PASSING(4'd15), .START(4'd0), .STAGE0(1'b0), .STAGE1(2'b00), .STAGE2(4'b0000)) the_Rom (.clk(clk), .reset(reset), .tick(1'b1), .A0(P0_Y), .A1(P1_Y), .A2(P2_Y), .Q0(Rom_Q0), .Q1(Rom_Q1), .Q2(Rom_Q2), .Q3(Rom_Q3), .Q4(Rom_Q4), .Q5(Rom_Q5), .Q6(Rom_Q6));
    Program_Shift #(.BITS(1), .START(1'b0)) the_Shift (.clk(clk), .reset(reset), .tick(1'b1), .A(JMP_Y), .Y(Shift_Y));
    Program_late #(.LATE(107), .BITS(107), .START(107'b00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000)) And_A_late_wire (.clk(clk), .reset(reset), .A(Shift_Y), .Y(And_A_late));
    Program_And the_And (.A(And_A_late), .B(Clock_Y), .Y(And_Y));
    Program_Register #(.START(4'b0101)) the_Register (.clk(clk), .reset(reset), .tick(1'b1), .W(WA_Y), .D0(D0_Y), .D1(D1_Y), .D2(D2_Y), .D3(D3_Y), .Q0(Register_Q0), .Q1(Register_Q1), .Q2(Register_Q2), .Q3(Register_Q3));
    Program_Register #(.START(4'b0000)) the_Register_2 (.clk(clk), .reset(reset), .tick(1'b1), .W(WB_Y), .D0(A0_Y), .D1(A1_Y), .D2(A2_Y), .D3(A3_Y), .Q0(Register_2_Q0), .Q1(Register_2_Q1), .Q2(Register_2_Q2), .Q3(Register_2_Q3));
    Program_Lamp the_P0 (.A(Delay_Y), .Y(P0_Y), .light(light_P0));
    Program_Lamp the_P1 (.A(Delay_2_Y), .Y(P1_Y), .light(light_P1));
    Program_late #(.LATE(49), .BITS(49), .START(49'b0000000000000000000000000000000000000000000000000)) P2_A_late_wire (.clk(clk), .reset(reset), .A(Counter_Q2), .Y(P2_A_late));
    Program_Lamp the_P2 (.A(P2_A_late), .Y(P2_Y), .light(light_P2));
    Program_Lamp the_D0 (.A(Rom_Q0), .Y(D0_Y), .light(light_D0));
    Program_Lamp the_D1 (.A(Rom_Q1), .Y(D1_Y), .light(light_D1));
    Program_Lamp the_D2 (.A(Rom_Q2), .Y(D2_Y), .light(light_D2));
    Program_Lamp the_D3 (.A(Rom_Q3), .Y(D3_Y), .light(light_D3));
    Program_Lamp the_WA (.A(Rom_Q4), .Y(WA_Y), .light(light_WA));
    Program_Lamp the_WB (.A(Rom_Q5), .Y(WB_Y), .light(light_WB));
    Program_Lamp the_JMP (.A(Rom_Q6), .Y(JMP_Y), .light(light_JMP));
    Program_Lamp the_A3 (.A(Register_Q3), .Y(A3_Y), .light(light_A3));
    Program_Lamp the_A2 (.A(Register_Q2), .Y(A2_Y), .light(light_A2));
    Program_Lamp the_A1 (.A(Register_Q1), .Y(A1_Y), .light(light_A1));
    Program_Lamp the_A0 (.A(Register_Q0), .Y(A0_Y), .light(light_A0));
    Program_Lamp the_B3 (.A(Register_2_Q3), .Y(B3_Y), .light(light_B3));
    Program_Lamp the_B2 (.A(Register_2_Q2), .Y(B2_Y), .light(light_B2));
    Program_Lamp the_B1 (.A(Register_2_Q1), .Y(B1_Y), .light(light_B1));
    Program_Lamp the_B0 (.A(Register_2_Q0), .Y(B0_Y), .light(light_B0));
    assign Q3 = B3_Y;
    assign Q2 = B2_Y;
    assign Q1 = B1_Y;
    assign Q0 = B0_Y;
endmodule

module Program_Clock #(parameter BITS = 0, START = 0) (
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

module Program_Counter #(parameter START = 0, OVER = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire C,
    input  wire R,
    output wire Q0,
    output wire Q1,
    output wire Q2,
    output wire Carry
);
    reg [2:0] number;
    reg over;
    wire [3:0] following = R ? 4'd0 : {1'b0, number} + {3'd0, C};
    assign {Q2, Q1, Q0} = number;
    assign Carry = over;
    always @(posedge clk)
        if (reset) number <= START;
        else if (tick) number <= following[2:0];
    always @(posedge clk)
        if (reset) over <= OVER;
        else if (tick) over <= following[3];
endmodule

module Program_late #(parameter LATE = 0, BITS = 0, START = 0) (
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

module Program_Delay (
    input  wire A,
    output wire Y
);
    wire [1:0] Y_for = 2'b10;
    assign Y = Y_for[{A}];
endmodule

module Program_Rom #(parameter PASSING = 0, START = 0, STAGE0 = 0, STAGE1 = 0, STAGE2 = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire A0,
    input  wire A1,
    input  wire A2,
    output wire Q0,
    output wire Q1,
    output wire Q2,
    output wire Q3,
    output wire Q4,
    output wire Q5,
    output wire Q6
);
    reg [3:0] passing, found;
    wire pulse0 = passing == 4'd0;
    reg [0:0] stage0;
    wire pulse1 = stage0[0] | (pulse0 & ~A0);
    reg [1:0] stage1;
    wire pulse2 = stage1[0] | (pulse1 & ~A1);
    reg [3:0] stage2;
    wire pulse3 = stage2[0] | (pulse2 & ~A2);
    reg [6:0] word;
    assign {Q6, Q5, Q4, Q3, Q2, Q1, Q0} = word;
    always @*
        case (found)
            4'd0: word = 7'b0010101;
            4'd1: word = 7'b0100000;
            4'd2: word = 7'b0011100;
            4'd3: word = 7'b0010011;
            4'd4: word = 7'b0100000;
            4'd5: word = 7'b1000000;
            4'd6: word = 7'b0000000;
            4'd7: word = 7'b0000000;
            default: word = 7'd0;
        endcase

    always @(posedge clk)
        if (reset) passing <= PASSING;
        else if (tick) passing <= passing + 4'd1;

    always @(posedge clk)
        if (reset) stage0 <= STAGE0;
        else if (tick) stage0 <= {pulse0 & A0, stage0} >> 1;

    always @(posedge clk)
        if (reset) stage1 <= STAGE1;
        else if (tick) stage1 <= {pulse1 & A1, stage1} >> 1;

    always @(posedge clk)
        if (reset) stage2 <= STAGE2;
        else if (tick) stage2 <= {pulse2 & A2, stage2} >> 1;

    always @(posedge clk)
        if (reset) found <= START;
        else if (tick) found <= pulse3 ? passing : found;
endmodule

module Program_Shift #(parameter BITS = 0, START = 0) (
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

module Program_And (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & B;
endmodule

module Program_Register #(parameter START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    input  wire W,
    input  wire D0,
    input  wire D1,
    input  wire D2,
    input  wire D3,
    output wire Q0,
    output wire Q1,
    output wire Q2,
    output wire Q3
);
    reg [3:0] kept;
    assign {Q3, Q2, Q1, Q0} = kept;
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= W ? {D3, D2, D1, D0} : kept;
endmodule

module Program_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule
