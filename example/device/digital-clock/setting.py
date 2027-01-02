"""The time at the start: the one of the computer, or the one that is given."""

import re
import sys
import time

from Pyjo.GetOpt import GetOpt


def read(text: str, seconds: bool = False) -> tuple[int, ...] | None:
    """The hour, the minute, and the second when there is one. Nothing when there is no such time."""
    found = re.fullmatch(r'(\d\d?):(\d\d)' + r':(\d\d)' * seconds, text)
    numbers = tuple(map(int, found.groups())) if found else ()
    return numbers if numbers and numbers[0] < 24 and max(numbers[1:]) < 60 else None


def asked(seconds: bool = False) -> tuple[int, ...]:
    """The time from the option --time, or the one of the computer without it."""
    opts = GetOpt().option('time=s', default=time.strftime('%H:%M:%S' if seconds else '%H:%M')).parse()
    start = read(opts.time, seconds) if opts and not sys.argv[1:] else None
    if not start:
        last = '0:00:00 to 23:59:59' if seconds else '0:00 to 23:59'
        raise SystemExit(f'Usage: {sys.argv[0]} [--time <from {last}, or now without it>]')
    return start
