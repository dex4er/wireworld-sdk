// OneBit from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module OneBit (
    input  wire clk,
    input  wire reset,
    input  wire A,
    input  wire B,
    output wire Less,
    output wire Equal,
    output wire Greater,
    output wire light_A_lt_B,
    output wire light_A_eq_B,
    output wire light_A_gt_B
);
    wire Not_Y;
    wire Not_2_Y;
    wire And_Y;
    wire And_2_Y;
    wire Nor_Y;
    wire A_lt_B_Y;
    wire A_eq_B_Y;
    wire A_gt_B_Y;

    OneBit_Not the_Not (.A(A), .Y(Not_Y));
    OneBit_Not the_Not_2 (.A(B), .Y(Not_2_Y));
    OneBit_And the_And (.A(Not_Y), .B(B), .Y(And_Y));
    OneBit_And the_And_2 (.A(A), .B(Not_2_Y), .Y(And_2_Y));
    OneBit_Nor the_Nor (.A(And_Y), .B(And_2_Y), .Y(Nor_Y));
    OneBit_Lamp the_A_lt_B (.A(And_Y), .Y(A_lt_B_Y), .light(light_A_lt_B));
    OneBit_Lamp the_A_eq_B (.A(Nor_Y), .Y(A_eq_B_Y), .light(light_A_eq_B));
    OneBit_Lamp the_A_gt_B (.A(And_2_Y), .Y(A_gt_B_Y), .light(light_A_gt_B));
    assign Less = A_lt_B_Y;
    assign Equal = A_eq_B_Y;
    assign Greater = A_gt_B_Y;
endmodule

module OneBit_Not (
    input  wire A,
    output wire Y
);
    assign Y = ~A;
endmodule

module OneBit_And (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & B;
endmodule

module OneBit_Nor (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = ~(A | B);
endmodule

module OneBit_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule
