// Kitt from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Kitt (
    input  wire clk,
    input  wire reset,
    output wire light_Lamp,
    output wire light_Lamp_2,
    output wire light_Lamp_3,
    output wire light_Lamp_4,
    output wire light_Lamp_5,
    output wire light_Lamp_6,
    output wire light_Lamp_7,
    output wire light_Lamp_8
);
    wire Loop_End1;
    wire Loop_There2;
    wire Loop_There3;
    wire Loop_There4;
    wire Loop_There5;
    wire Loop_There6;
    wire Loop_There7;
    wire Loop_End8;
    wire Loop_Back2;
    wire Loop_Back3;
    wire Loop_Back4;
    wire Loop_Back5;
    wire Loop_Back6;
    wire Loop_Back7;
    wire Or_Y;
    wire Or_2_Y;
    wire Or_3_Y;
    wire Or_4_Y;
    wire Or_5_Y;
    wire Or_6_Y;
    wire Lamp_Y;
    wire Lamp_2_Y;
    wire Lamp_3_Y;
    wire Lamp_4_Y;
    wire Lamp_5_Y;
    wire Lamp_6_Y;
    wire Lamp_7_Y;
    wire Lamp_8_Y;

    Kitt_Loop #(.BITS(91), .START(91'b0000000000000000000000000000000000000000000000000000000000000000000000000000000000000111111)) the_Loop (.clk(clk), .reset(reset), .tick(1'b1), .End1(Loop_End1), .There2(Loop_There2), .There3(Loop_There3), .There4(Loop_There4), .There5(Loop_There5), .There6(Loop_There6), .There7(Loop_There7), .End8(Loop_End8), .Back2(Loop_Back2), .Back3(Loop_Back3), .Back4(Loop_Back4), .Back5(Loop_Back5), .Back6(Loop_Back6), .Back7(Loop_Back7));
    Kitt_Or the_Or (.A(Loop_There2), .B(Loop_Back2), .Y(Or_Y));
    Kitt_Or the_Or_2 (.A(Loop_There3), .B(Loop_Back3), .Y(Or_2_Y));
    Kitt_Or the_Or_3 (.A(Loop_There4), .B(Loop_Back4), .Y(Or_3_Y));
    Kitt_Or the_Or_4 (.A(Loop_There5), .B(Loop_Back5), .Y(Or_4_Y));
    Kitt_Or the_Or_5 (.A(Loop_There6), .B(Loop_Back6), .Y(Or_5_Y));
    Kitt_Or the_Or_6 (.A(Loop_There7), .B(Loop_Back7), .Y(Or_6_Y));
    Kitt_Lamp the_Lamp (.A(Loop_End1), .Y(Lamp_Y), .light(light_Lamp));
    Kitt_Lamp the_Lamp_2 (.A(Or_Y), .Y(Lamp_2_Y), .light(light_Lamp_2));
    Kitt_Lamp the_Lamp_3 (.A(Or_2_Y), .Y(Lamp_3_Y), .light(light_Lamp_3));
    Kitt_Lamp the_Lamp_4 (.A(Or_3_Y), .Y(Lamp_4_Y), .light(light_Lamp_4));
    Kitt_Lamp the_Lamp_5 (.A(Or_4_Y), .Y(Lamp_5_Y), .light(light_Lamp_5));
    Kitt_Lamp the_Lamp_6 (.A(Or_5_Y), .Y(Lamp_6_Y), .light(light_Lamp_6));
    Kitt_Lamp the_Lamp_7 (.A(Or_6_Y), .Y(Lamp_7_Y), .light(light_Lamp_7));
    Kitt_Lamp the_Lamp_8 (.A(Loop_End8), .Y(Lamp_8_Y), .light(light_Lamp_8));
endmodule

module Kitt_Loop #(parameter BITS = 0, START = 0) (
    input  wire clk,
    input  wire reset,
    input  wire tick,
    output wire End1,
    output wire There2,
    output wire There3,
    output wire There4,
    output wire There5,
    output wire There6,
    output wire There7,
    output wire End8,
    output wire Back2,
    output wire Back3,
    output wire Back4,
    output wire Back5,
    output wire Back6,
    output wire Back7
);
    reg [BITS-1:0] kept;
    assign End1 = kept[3];
    assign There2 = kept[86];
    assign There3 = kept[81];
    assign There4 = kept[76];
    assign There5 = kept[71];
    assign There6 = kept[66];
    assign There7 = kept[61];
    assign End8 = kept[48];
    assign Back2 = kept[14];
    assign Back3 = kept[19];
    assign Back4 = kept[24];
    assign Back5 = kept[29];
    assign Back6 = kept[34];
    assign Back7 = kept[39];
    always @(posedge clk)
        if (reset) kept <= START;
        else if (tick) kept <= {kept[0], kept} >> 1;
endmodule

module Kitt_Or (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A | B;
endmodule

module Kitt_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule
