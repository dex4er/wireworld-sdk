"""AND and OR of one NAND and one NOR.

Each of them is a gate with an inverter behind it, and both NAND and NOR can be the inverter, when they get the same
signal on both inputs. So with two kinds of parts nothing changes in the logic, and one can take whichever is at hand.
"""

import sys

from gates import build, nand, nor, show

from wirematrix import Endpoint, choose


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
    circuits = choose(circuits, sys.argv[1:])
    show(*circuits)
