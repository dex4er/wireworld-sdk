"""Bytes that go through a circuit one bit after another, as through the serial port of a computer."""

from __future__ import annotations

from collections import deque
from collections.abc import Iterator, Sequence
from itertools import islice
from typing import Self

from .circuit import Circuit
from .stream import Stream, StreamError
from .verify import Inputs

# The bits of a byte, which go from the lowest one on.
BYTE = 8
START = 'Start'


class SerialPort:
    """A circuit at work, which stands still between two messages.

    send() puts the bytes on the input, bit after bit, with a signal on the start together with the first bit, and gives back as
    many bytes from the output. Each message meets a circuit that has done with the one before.

    The names of the pins are needed only when there are others than these: an input with the name Start, or none, one
    more for the data, and one output.

    The circuit may answer some periods later than its delay tells, as a Shift in it does not count there. This number is late.
    """

    def __init__(
        self,
        circuit: Circuit,
        late: int = 0,
        data: str | None = None,
        start: str | None = None,
        out: str | None = None,
        engine: str = 'model',
        speed: int | None = None,
    ) -> None:
        if late < 0:
            raise StreamError(f'the answer cannot come before the message, {late} periods later')
        inputs, outputs = list(circuit.input), list(circuit.output)
        start = START if start is None and START in inputs else start
        self._start = None if start is None else chosen(circuit, 'input', inputs, start)
        self._data = chosen(circuit, 'input', [name for name in inputs if name != self._start], data)
        self._out = chosen(circuit, 'output', outputs, out)
        stream = Stream(circuit, engine=engine, speed=speed)
        self._behind = stream.behind
        # How much silence comes out before the first bit of an answer.
        self._late = stream.behind + late
        self._message = b''
        self._answers = stream.answers(self._slots())
        # It starts now and not with the first message, so a window is there from the beginning.
        next(self._answers)

    def _slots(self) -> Iterator[Inputs]:
        # As much silence as the first answer needs to come out.
        yield from ({} for _ in range(1 + self._behind))
        while True:
            first = True
            for byte in self._message:
                for bit in range(BYTE):
                    slot = {self._data: bool(byte >> bit & 1)}
                    if self._start:
                        slot[self._start] = first
                    first = False
                    yield slot
            # And as much as the last bit needs. Only then the next message is taken.
            yield from ({} for _ in range(self._late))

    def send(self, message: bytes) -> bytes:
        """What comes out for these bytes."""
        if not message:
            return b''
        self._message = message
        deque(islice(self._answers, self._late), maxlen=0)
        bits = [answer[self._out] for answer in islice(self._answers, BYTE * len(message))]
        if len(bits) < BYTE * len(message):
            # After close(), or when the engine has stopped.
            raise StreamError('the port is closed')
        return sum(on << place for place, on in enumerate(bits)).to_bytes(len(message), 'little')

    def close(self) -> None:
        self._answers.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()


def chosen(circuit: Circuit, kind: str, names: Sequence[str], name: str | None) -> str:
    """The pin with this name, or the only one that there is."""
    if name is None and len(names) == 1:
        return names[0]
    if name is not None and name in names:
        return name
    there = ', '.join(names) or 'none'
    wanted = f'one {kind} has to be chosen' if name is None else f'no {kind} {name}'
    raise StreamError(f'{circuit.name}: {wanted}, there is {there}')
