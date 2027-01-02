// Gates from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module Gates (
    input  wire clk,
    input  wire reset,
    input  wire D1,
    input  wire D3,
    input  wire S0,
    input  wire S1,
    input  wire D2,
    input  wire D0,
    output wire Y
);
    wire Not_Y;
    wire CrossAnd_Y;
    wire And_Y;
    wire CrossAnd_2_Y;
    wire And_2_Y;
    wire CrossAnd_3_Y;
    wire Not_2_Y;
    wire And_3_Y;
    wire CrossAnd_4_Y;
    wire Not_3_Y;
    wire And_4_Y;
    wire Or_Y;
    wire Or_2_Y;
    wire Or_3_Y;

    Gates_Not the_Not (.A(S0), .Y(Not_Y));
    Gates_CrossAnd the_CrossAnd (.A(S0), .B(D3), .Y(CrossAnd_Y), .Z());
    Gates_And the_And (.A(D1), .B(S0), .Y(And_Y));
    Gates_CrossAnd the_CrossAnd_2 (.A(Not_Y), .B(D2), .Y(CrossAnd_2_Y), .Z());
    Gates_And the_And_2 (.A(Not_Y), .B(D0), .Y(And_2_Y));
    Gates_CrossAnd the_CrossAnd_3 (.A(S1), .B(CrossAnd_Y), .Y(CrossAnd_3_Y), .Z());
    Gates_Not the_Not_2 (.A(S1), .Y(Not_2_Y));
    Gates_And the_And_3 (.A(And_Y), .B(Not_2_Y), .Y(And_3_Y));
    Gates_CrossAnd the_CrossAnd_4 (.A(S1), .B(CrossAnd_2_Y), .Y(CrossAnd_4_Y), .Z());
    Gates_Not the_Not_3 (.A(S1), .Y(Not_3_Y));
    Gates_And the_And_4 (.A(Not_3_Y), .B(And_2_Y), .Y(And_4_Y));
    Gates_Or the_Or (.A(And_3_Y), .B(CrossAnd_3_Y), .Y(Or_Y));
    Gates_Or the_Or_2 (.A(CrossAnd_4_Y), .B(And_4_Y), .Y(Or_2_Y));
    Gates_Or the_Or_3 (.A(Or_Y), .B(Or_2_Y), .Y(Or_3_Y));
    assign Y = Or_3_Y;
endmodule

module Gates_Not (
    input  wire A,
    output wire Y
);
    assign Y = ~A;
endmodule

module Gates_CrossAnd (
    input  wire A,
    input  wire B,
    output wire Y,
    output wire Z
);
    assign Y = A & B;
    assign Z = A;
endmodule

module Gates_And (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A & B;
endmodule

module Gates_Or (
    input  wire A,
    input  wire B,
    output wire Y
);
    assign Y = A | B;
endmodule
