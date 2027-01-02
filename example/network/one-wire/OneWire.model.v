// OneWire from the elements of its model. It is made by wirematrix export.
//
// Each tick of clk is a period of 6 generations in WireWorld. After a tick with reset all is as at the start.

module OneWire (
    input  wire clk,
    input  wire reset,
    output wire Y1,
    output wire Y0,
    output wire Y2,
    output wire Y3,
    output wire light_Lamp,
    output wire light_Lamp_2,
    output wire light_Lamp_3,
    output wire light_Lamp_4,
    output wire light_Lamp_5,
    output wire light_Lamp_6,
    output wire light_Lamp_7,
    output wire light_Lamp_8
);
    wire Sender_BitSequence_Q;
    wire Sender_BitSequence_2_Q;
    wire Sender_Multiplexer_Y;
    wire Sender_Multiplexer_2_Y;
    wire Sender_Multiplexer_3_Y;
    wire Receiver_BitSequence_Q;
    wire Receiver_BitSequence_2_Q;
    wire Receiver_Demultiplexer_Y;
    wire Receiver_Demultiplexer_Z;
    wire Receiver_Demultiplexer_2_Y;
    wire Receiver_Demultiplexer_2_Z;
    wire Receiver_Demultiplexer_3_Y;
    wire Receiver_Demultiplexer_3_Z;
    wire BitSequence_Q;
    wire BitSequence_2_Q;
    wire BitSequence_3_Q;
    wire BitSequence_4_Q;
    wire Lamp_Y;
    wire Lamp_2_Y;
    wire Lamp_3_Y;
    wire Lamp_4_Y;
    wire Lamp_5_Y;
    wire Lamp_6_Y;
    wire Lamp_7_Y;
    wire Lamp_8_Y;

    OneWire_BitSequence #(.BITS(4), .START(4'b0101)) the_Sender_BitSequence (.clk(clk), .reset(reset), .tick(1'b1), .Q(Sender_BitSequence_Q));
    OneWire_BitSequence #(.BITS(4), .START(4'b0110)) the_Sender_BitSequence_2 (.clk(clk), .reset(reset), .tick(1'b1), .Q(Sender_BitSequence_2_Q));
    OneWire_Multiplexer the_Sender_Multiplexer (.A(Lamp_2_Y), .B(Lamp_Y), .S(Sender_BitSequence_Q), .Y(Sender_Multiplexer_Y));
    OneWire_Multiplexer the_Sender_Multiplexer_2 (.A(Lamp_3_Y), .B(Lamp_4_Y), .S(Sender_BitSequence_Q), .Y(Sender_Multiplexer_2_Y));
    OneWire_Multiplexer the_Sender_Multiplexer_3 (.A(Sender_Multiplexer_Y), .B(Sender_Multiplexer_2_Y), .S(Sender_BitSequence_2_Q), .Y(Sender_Multiplexer_3_Y));
    OneWire_BitSequence #(.BITS(4), .START(4'b0110)) the_Receiver_BitSequence (.clk(clk), .reset(reset), .tick(1'b1), .Q(Receiver_BitSequence_Q));
    OneWire_BitSequence #(.BITS(4), .START(4'b0101)) the_Receiver_BitSequence_2 (.clk(clk), .reset(reset), .tick(1'b1), .Q(Receiver_BitSequence_2_Q));
    OneWire_Demultiplexer the_Receiver_Demultiplexer (.A(Sender_Multiplexer_3_Y), .S(Receiver_BitSequence_Q), .Y(Receiver_Demultiplexer_Y), .Z(Receiver_Demultiplexer_Z));
    OneWire_Demultiplexer the_Receiver_Demultiplexer_2 (.A(Receiver_Demultiplexer_Y), .S(Receiver_BitSequence_2_Q), .Y(Receiver_Demultiplexer_2_Y), .Z(Receiver_Demultiplexer_2_Z));
    OneWire_Demultiplexer the_Receiver_Demultiplexer_3 (.A(Receiver_Demultiplexer_Z), .S(Receiver_BitSequence_2_Q), .Y(Receiver_Demultiplexer_3_Y), .Z(Receiver_Demultiplexer_3_Z));
    OneWire_BitSequence #(.BITS(80), .START(80'b00000000000000000000000011111111000000001111111100000000111111110000000011111111)) the_BitSequence (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_Q));
    OneWire_BitSequence #(.BITS(80), .START(80'b00000000000000000000000000000000000000000000000000000000000000000000000011111111)) the_BitSequence_2 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_2_Q));
    OneWire_BitSequence #(.BITS(80), .START(80'b00000000000000000000000000000000000000001111111111111111111111110000000011111111)) the_BitSequence_3 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_3_Q));
    OneWire_BitSequence #(.BITS(80), .START(80'b00000000000000000000000011111111000000001111111111111111111111110000000011111111)) the_BitSequence_4 (.clk(clk), .reset(reset), .tick(1'b1), .Q(BitSequence_4_Q));
    OneWire_Lamp the_Lamp (.A(BitSequence_Q), .Y(Lamp_Y), .light(light_Lamp));
    OneWire_Lamp the_Lamp_2 (.A(BitSequence_2_Q), .Y(Lamp_2_Y), .light(light_Lamp_2));
    OneWire_Lamp the_Lamp_3 (.A(BitSequence_3_Q), .Y(Lamp_3_Y), .light(light_Lamp_3));
    OneWire_Lamp the_Lamp_4 (.A(BitSequence_4_Q), .Y(Lamp_4_Y), .light(light_Lamp_4));
    OneWire_Lamp the_Lamp_5 (.A(Receiver_Demultiplexer_2_Z), .Y(Lamp_5_Y), .light(light_Lamp_5));
    OneWire_Lamp the_Lamp_6 (.A(Receiver_Demultiplexer_2_Y), .Y(Lamp_6_Y), .light(light_Lamp_6));
    OneWire_Lamp the_Lamp_7 (.A(Receiver_Demultiplexer_3_Y), .Y(Lamp_7_Y), .light(light_Lamp_7));
    OneWire_Lamp the_Lamp_8 (.A(Receiver_Demultiplexer_3_Z), .Y(Lamp_8_Y), .light(light_Lamp_8));
    assign Y1 = Lamp_5_Y;
    assign Y0 = Lamp_6_Y;
    assign Y2 = Lamp_7_Y;
    assign Y3 = Lamp_8_Y;
endmodule

module OneWire_BitSequence #(parameter BITS = 0, START = 0) (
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

module OneWire_Multiplexer (
    input  wire A,
    input  wire B,
    input  wire S,
    output wire Y
);
    assign Y = S ? B : A;
endmodule

module OneWire_Demultiplexer (
    input  wire A,
    input  wire S,
    output wire Y,
    output wire Z
);
    assign Y = A & ~S;
    assign Z = A & S;
endmodule

module OneWire_Lamp (
    input  wire A,
    output wire Y,
    output wire light
);
    assign Y = A;
    assign light = A;
endmodule
