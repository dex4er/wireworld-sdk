// FourBits from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module FourBits (
    input  wire clk,
    input  wire reset,
    input  wire A0,
    input  wire B0,
    input  wire A1,
    input  wire B1,
    input  wire A2,
    input  wire B2,
    input  wire A3,
    input  wire B3,
    output wire Greater,
    output wire Less,
    output wire Equal,
    output wire light_A_lt_B,
    output wire light_A_eq_B,
    output wire light_A_gt_B
);
    wire Xor_Y;
    wire Nimply_Y;
    wire Not_Y;
    wire Link_Greater;
    wire Link_Equal;
    wire Link_2_Greater;
    wire Link_2_Equal;
    wire Link_3_Greater;
    wire Link_3_Equal;
    wire Nor_Y;
    wire A_gt_B_Y;
    wire A_lt_B_Y;
    wire A_eq_B_Y;

    FourBits_Xor the_Xor (.A(A0), .B(B0), .Y(Xor_Y));
    FourBits_Nimply the_Nimply (.A(Xor_Y), .B(B0), .Y(Nimply_Y));
    FourBits_Not the_Not (.A(Xor_Y), .Y(Not_Y));
    FourBits_Link the_Link (.A(A1), .B(B1), .G(Nimply_Y), .E(Not_Y), .Greater(Link_Greater), .Equal(Link_Equal));
    FourBits_Link the_Link_2 (.A(A2), .B(B2), .G(Link_Greater), .E(Link_Equal), .Greater(Link_2_Greater), .Equal(Link_2_Equal));
    FourBits_Link the_Link_3 (.A(A3), .B(B3), .G(Link_2_Greater), .E(Link_2_Equal), .Greater(Link_3_Greater), .Equal(Link_3_Equal));
    FourBits_Nor the_Nor (.A(Link_3_Greater), .B(Link_3_Equal), .Y(Nor_Y));
    FourBits_Lamp the_A_gt_B (.A(Link_3_Greater), .Y(A_gt_B_Y), .light(light_A_gt_B));
    FourBits_Lamp the_A_lt_B (.A(Nor_Y), .Y(A_lt_B_Y), .light(light_A_lt_B));
    FourBits_Lamp the_A_eq_B (.A(Link_3_Equal), .Y(A_eq_B_Y), .light(light_A_eq_B));
    assign Greater = A_gt_B_Y;
    assign Less = A_lt_B_Y;
    assign Equal = A_eq_B_Y;
endmodule

module FourBits_Xor (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A ^ B;
endmodule

module FourBits_Nimply (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & ~B;
endmodule

module FourBits_Not (
    input  wire A,
    output wire Y
);
    assign Y = ~A;
endmodule

module FourBits_Link (
    input  wire A,
    input  wire B,
    input  wire G,
    input  wire E,
    output wire Greater,
    output wire Equal
);
    wire [15:0] Greater_for = 16'b1011001010110010;
    assign Greater = Greater_for[{E, G, B, A}];
    wire [15:0] Equal_for = 16'b1001100100000000;
    assign Equal = Equal_for[{E, G, B, A}];
endmodule

module FourBits_Nor (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = ~(A | B);
endmodule

module FourBits_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule
