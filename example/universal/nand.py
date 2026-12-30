import sys

from gates import build, nand, show

from wireworld import Endpoint, choose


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


circuits = [
    build('NandNot', not_, 'A'),
    build('NandAnd', and_),
    build('NandOr', or_),
    build('NandNor', nor),
    build('NandXor', xor),
    build('NandXnor', xnor),
]

if __name__ == '__main__':
    # Only the circuits named in the arguments, if there are any.
    circuits = choose(circuits, sys.argv[1:])
    show(*circuits)
