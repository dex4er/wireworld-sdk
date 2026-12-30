from gates import build, nand, show

from wireworld import Endpoint


def not_(a: Endpoint) -> Endpoint:
    return nand(a, a)


def and_(a: Endpoint, b: Endpoint) -> Endpoint:
    return not_(nand(a, b))


def or_(a: Endpoint, b: Endpoint) -> Endpoint:
    return nand(not_(a), not_(b))


def nor(a: Endpoint, b: Endpoint) -> Endpoint:
    return not_(or_(a, b))


def xor(a: Endpoint, b: Endpoint) -> Endpoint:
    both = nand(a, b)
    return nand(nand(a, both), nand(both, b))


def xnor(a: Endpoint, b: Endpoint) -> Endpoint:
    return not_(xor(a, b))


NOT = build('NandNot', not_, 'A')
AND = build('NandAnd', and_)
OR = build('NandOr', or_)
NOR = build('NandNor', nor)
XOR = build('NandXor', xor)
XNOR = build('NandXnor', xnor)

if __name__ == '__main__':
    show(NOT, AND, OR, NOR, XOR, XNOR)
