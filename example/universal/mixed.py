from gates import build, nand, nor, show

from wireworld import Endpoint


def and_(a: Endpoint, b: Endpoint) -> Endpoint:
    result = nand(a, b)
    return nor(result, result)


def or_(a: Endpoint, b: Endpoint) -> Endpoint:
    result = nor(a, b)
    return nand(result, result)


AND = build('MixedAnd', and_)
OR = build('MixedOr', or_)

if __name__ == '__main__':
    show(AND, OR)
