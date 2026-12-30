"""Named streams of random numbers.

Each use of chance gets its own stream, named after what it is for and what it belongs to,
such as the arrivals of one store on one day. Drawing from one stream never moves another. So
adding a store, a day or a new kind of chance event leaves every other number as it was.
"""

from random import Random


def stream(seed: int, name: str, *parts: object) -> Random:
    """The stream with this name. The same arguments always give the same numbers.

    The seed is a piece of text. Python turns text into the same starting point on every run,
    which its built-in hash() does not. parts are joined with "/", so use parts whose text
    cannot be mistaken for a different list of parts.
    """
    return Random(f"runtime-v1/{seed}/{name}/{'/'.join(str(part) for part in parts)}")
