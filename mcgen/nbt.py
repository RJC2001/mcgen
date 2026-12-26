"""Reading and writing NBT, the format of the game's structure files.

Plain Python values stand for tags: ``int`` is an Int, ``float`` a Double,
``str`` a String, ``bool`` a Byte, ``dict`` a Compound and ``list`` a List.
The classes below stand for the tags that Python has no type for.
"""

from __future__ import annotations

import gzip
import io
import struct


class Byte(int):
    pass


class Short(int):
    pass


class Long(int):
    pass


class Float(float):
    pass


_NUMBERS = {1: (">b", Byte), 2: (">h", Short), 3: (">i", int), 4: (">q", Long),
            5: (">f", Float), 6: (">d", float)}


def _tag(value) -> int:
    for kind, number in ((bool, 1), (Byte, 1), (Short, 2), (Long, 4), (Float, 5), (int, 3),
                         (float, 6), (str, 8), (list, 9), (tuple, 9), (dict, 10)):
        if isinstance(value, kind):
            return number
    raise TypeError(f"No NBT tag for {type(value).__name__}")


def _text(value: str) -> bytes:
    data = value.encode("utf-8")
    return struct.pack(">H", len(data)) + data


def _write(out, tag: int, value) -> None:
    if tag in _NUMBERS:
        out.write(struct.pack(_NUMBERS[tag][0], value))
    elif tag == 8:
        out.write(_text(value))
    elif tag == 9:
        kind = _tag(value[0]) if value else 0
        out.write(struct.pack(">bi", kind, len(value)))
        for item in value:
            if _tag(item) != kind:
                raise TypeError("A list holds tags of one kind")
            _write(out, kind, item)
    else:
        for key, item in value.items():
            kind = _tag(item)
            out.write(struct.pack(">b", kind) + _text(key))
            _write(out, kind, item)
        out.write(b"\0")


def dumps(root: dict) -> bytes:
    """The compound as a gzipped NBT file; the same data gives the same bytes."""
    out = io.BytesIO()
    out.write(b"\x0a" + _text(""))
    _write(out, 10, root)
    return gzip.compress(out.getvalue(), mtime=0)


def _read(data: io.BytesIO, tag: int):
    def number(form: str):
        return struct.unpack(form, data.read(struct.calcsize(form)))[0]

    if tag in _NUMBERS:
        form, kind = _NUMBERS[tag]
        return kind(number(form))
    if tag == 7:
        return list(data.read(number(">i")))
    if tag == 8:
        return data.read(number(">H")).decode("utf-8", "replace")
    if tag == 9:
        kind, count = number(">b"), number(">i")
        return [_read(data, kind) for _ in range(count)]
    if tag == 10:
        found = {}
        while kind := number(">b"):
            key = data.read(number(">H")).decode("utf-8", "replace")
            found[key] = _read(data, kind)
        return found
    if tag in (11, 12):
        return [number(">i" if tag == 11 else ">q") for _ in range(number(">i"))]
    raise ValueError(f"Unknown NBT tag {tag}")


def loads(raw: bytes) -> dict:
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    data = io.BytesIO(raw)
    if data.read(1) != b"\x0a":
        raise ValueError("Not an NBT file")
    data.read(struct.unpack(">H", data.read(2))[0])
    return _read(data, 10)
