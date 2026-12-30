import sys

from gates import build, nand, nor, show

from wireworld import Endpoint, choose


def and_(a: Endpoint, b: Endpoint) -> Endpoint:
    result = nand(a, b)
    return nor(result, result)


def or_(a: Endpoint, b: Endpoint) -> Endpoint:
    result = nor(a, b)
    return nand(result, result)


circuits = [
    build('MixedAnd', and_),
    build('MixedOr', or_),
]

if __name__ == '__main__':
    # Only the circuits named in the arguments, if there are any.
    circuits = choose(circuits, sys.argv[1:])
    show(*circuits)
