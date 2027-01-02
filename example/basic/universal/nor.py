"""All the gates made of NOR alone.

NOR is "neither": it is 1 only when A and B are both 0. As NAND, it is enough for everything. The computer that took
people to the Moon, the Apollo Guidance Computer, was made of thousands of NOR gates and of no other ones: a single
kind of part was easier to test and to trust.

The formulas mirror the ones in nand.py, with AND and OR changing places. AND takes two gates there and three here,
and OR the other way round.
"""

import sys

from gates import build, nor, show

from wirematrix import Endpoint, choose


# The same signal on both inputs: "neither" is then simply "not".
def not_(a: Endpoint) -> Endpoint:
    return nor(a, a)


# "Not neither" is "any".
def or_(a: Endpoint, b: Endpoint) -> Endpoint:
    return not_(nor(a, b))


# De Morgan's law: "A and B" is the same as "neither of them is missing".
def and_(a: Endpoint, b: Endpoint) -> Endpoint:
    return nor(not_(a), not_(b))


# "Not both".
def nand(a: Endpoint, b: Endpoint) -> Endpoint:
    return not_(and_(a, b))


# The trick with four gates. The first one tells that neither A nor B is there. With its help, one of the two in the
# middle is 1 only for B alone, and the other only for A alone. The last one is 1 when neither of these happens, so
# when A and B are the same. NOR gives XNOR first, where NAND gives XOR.
def xnor(a: Endpoint, b: Endpoint) -> Endpoint:
    neither = nor(a, b)
    return nor(nor(a, neither), nor(neither, b))


# "Different" is "not the same".
def xor(a: Endpoint, b: Endpoint) -> Endpoint:
    return not_(xnor(a, b))


# "A without B" is "not B, but not neither of them".
def nimply(a: Endpoint, b: Endpoint) -> Endpoint:
    return nor(nor(a, b), b)


# "If A, then B" is broken only by A without B.
def imply(a: Endpoint, b: Endpoint) -> Endpoint:
    return not_(nimply(a, b))


circuits = [
    build('NorNot', not_, 'A'),
    build('NorOr', or_),
    build('NorAnd', and_),
    build('NorNand', nand),
    build('NorXnor', xnor),
    build('NorXor', xor),
    build('NorNimply', nimply),
    build('NorImply', imply),
]

if __name__ == '__main__':
    circuits = choose(circuits, sys.argv[1:])
    show(*circuits)
