// Textbook from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Textbook (
    input  wire clk,
    input  wire reset,
    input  wire A,
    input  wire S,
    input  wire B,
    output wire Y
);
    wire Not_Y;
    wire And_Y;
    wire And_2_Y;
    wire Or_Y;

    Textbook_Not the_Not (.A(S), .Y(Not_Y));
    Textbook_And the_And (.A(A), .B(Not_Y), .Y(And_Y));
    Textbook_And the_And_2 (.A(S), .B(B), .Y(And_2_Y));
    Textbook_Or the_Or (.A(And_Y), .B(And_2_Y), .Y(Or_Y));
    assign Y = Or_Y;
endmodule

module Textbook_Not (
    input  wire A,
    output wire Y
);
    assign Y = ~A;
endmodule

module Textbook_And (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & B;
endmodule

module Textbook_Or (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A | B;
endmodule
