// Link from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 5 generations in WireWorld. After a tick with reset all is as at the start.

module Link (
    input  wire clk,
    input  wire reset,
    input  wire A,
    input  wire B,
    input  wire G,
    input  wire E,
    output wire Greater,
    output wire Equal
);
    wire Xor_Y;
    wire Nimply_Y;
    wire Nimply_2_Y;
    wire Or_Y;
    wire Nimply_3_Y;

    Link_Xor the_Xor (.A(A), .B(B), .Y(Xor_Y));
    Link_Nimply the_Nimply (.A(Xor_Y), .B(B), .Y(Nimply_Y));
    Link_Nimply the_Nimply_2 (.A(G), .B(Xor_Y), .Y(Nimply_2_Y));
    Link_Or the_Or (.A(Nimply_Y), .B(Nimply_2_Y), .Y(Or_Y));
    Link_Nimply the_Nimply_3 (.A(E), .B(Xor_Y), .Y(Nimply_3_Y));
    assign Greater = Or_Y;
    assign Equal = Nimply_3_Y;
endmodule

module Link_Xor (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A ^ B;
endmodule

module Link_Nimply (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & ~B;
endmodule

module Link_Or (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A | B;
endmodule
