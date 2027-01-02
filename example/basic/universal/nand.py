"""All the gates made of NAND alone.

NAND is "not both": it is 0 only when A and B are both 1. It has a "not" and an "and" in it, and these two are enough
to say everything that logic can say, so any other gate can be built of it, and any computer. It is not only a
curiosity. A factory that makes one part well makes everything, and in the chips of today NAND takes 4 transistors,
while AND takes 6, as it is a NAND with an inverter.

The price is time. Each gate adds its own delay, so a gate made of three levels of NAND answers later than one made
for the purpose.

In WireWorld NAND has a clock inside, as it has to make an electron when none comes. So all these circuits work in a
rhythm of 4 generations, and signals come to every gate in that rhythm.
"""

import sys

from gates import build, nand, show

from wirematrix import Endpoint, choose


# The same signal on both inputs: "not both" is then simply "not".
def not_(a: Endpoint) -> Endpoint:
    return nand(a, a)


# "Not not both" is "both".
def and_(a: Endpoint, b: Endpoint) -> Endpoint:
    return not_(nand(a, b))


# De Morgan's law: "A or B" is the same as "not both of them are missing".
def or_(a: Endpoint, b: Endpoint) -> Endpoint:
    return nand(not_(a), not_(b))


# "Neither" is "not any".
def nor(a: Endpoint, b: Endpoint) -> Endpoint:
    return not_(or_(a, b))


# The trick with four gates. The first one tells that A and B are not both there. With its help, the upper one is 0
# only for A alone, and the lower one only for B alone. The last one is 1 when any of these two is 0.
def xor(a: Endpoint, b: Endpoint) -> Endpoint:
    both = nand(a, b)
    return nand(nand(a, both), nand(both, b))


# "The same" is "not different".
def xnor(a: Endpoint, b: Endpoint) -> Endpoint:
    return not_(xor(a, b))


# "If A, then B" is broken only by A without B, and "A without B" is "A, but not both".
def imply(a: Endpoint, b: Endpoint) -> Endpoint:
    return nand(a, nand(a, b))


# "A without B" itself.
def nimply(a: Endpoint, b: Endpoint) -> Endpoint:
    return not_(imply(a, b))


circuits = [
    build('NandNot', not_, 'A'),
    build('NandAnd', and_),
    build('NandOr', or_),
    build('NandNor', nor),
    build('NandXor', xor),
    build('NandXnor', xnor),
    build('NandImply', imply),
    build('NandNimply', nimply),
]

if __name__ == '__main__':
    circuits = choose(circuits, sys.argv[1:])
    show(*circuits)
