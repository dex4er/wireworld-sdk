from gates import build, nor, show

from wireworld import Endpoint


def not_(a: Endpoint) -> Endpoint:
    return nor(a, a)


def or_(a: Endpoint, b: Endpoint) -> Endpoint:
    return not_(nor(a, b))


def and_(a: Endpoint, b: Endpoint) -> Endpoint:
    return nor(not_(a), not_(b))


def nand(a: Endpoint, b: Endpoint) -> Endpoint:
    return not_(and_(a, b))


def xnor(a: Endpoint, b: Endpoint) -> Endpoint:
    neither = nor(a, b)
    return nor(nor(a, neither), nor(neither, b))


def xor(a: Endpoint, b: Endpoint) -> Endpoint:
    return not_(xnor(a, b))


NOT = build('NorNot', not_, 'A')
OR = build('NorOr', or_)
AND = build('NorAnd', and_)
NAND = build('NorNand', nand)
XNOR = build('NorXnor', xnor)
XOR = build('NorXor', xor)

if __name__ == '__main__':
    show(NOT, OR, AND, NAND, XNOR, XOR)
