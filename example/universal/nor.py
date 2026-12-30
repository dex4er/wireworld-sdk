import sys

from gates import build, nor, show

from wireworld import Endpoint, choose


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


circuits = [
    build('NorNot', not_, 'A'),
    build('NorOr', or_),
    build('NorAnd', and_),
    build('NorNand', nand),
    build('NorXnor', xnor),
    build('NorXor', xor),
]

if __name__ == '__main__':
    # Only the circuits named in the arguments, if there are any.
    circuits = choose(circuits, sys.argv[1:])
    show(*circuits)
