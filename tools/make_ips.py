"""Encode a standard IPS patch and check it with the project's IPS reader."""
import re

from feasibility.apply_ips import apply_ips

MAX_COUNT = 0xFFFF
EOF_OFFSET = int.from_bytes(b"EOF", "big")
# Eight bytes pay for a repeat record, plus five if it splits a literal.
REPEAT = re.compile(rb"(.)\1{13,}", re.DOTALL)


def changed_ranges(base, target):
    """Bridge short equal gaps that cost no more than another record header."""
    start = None
    end = 0
    for i, (old, new) in enumerate(zip(base, target)):
        if old != new:
            if start is None:
                start = i
            end = i + 1
        elif start is not None and i - end >= 5:
            yield start, end
            start = None
    if start is not None:
        yield start, end
    # Include all growth, even trailing zeroes. IPS readers can pad differently.
    if len(target) > len(base):
        yield len(base), len(target)


def make_ips(base, target):
    if not len(base) <= len(target) <= 0x1000000:
        raise ValueError("Expected a non-shrinking IPS target of at most 16 MiB")
    patch = bytearray(b"PATCH")

    def emit(start, end, repeat=False):
        while start < end:
            # An offset spelling EOF would terminate the patch. Include the
            # preceding byte in a short literal, even at a 65535-byte split.
            if start == EOF_OFFSET:
                patch.extend((start - 1).to_bytes(3, "big") + b"\x00\x02")
                patch.extend(target[start - 1:start + 1])
                start += 1
                continue
            count = min(end - start, MAX_COUNT)
            patch.extend(start.to_bytes(3, "big"))
            if repeat:
                patch.extend(b"\x00\x00" + count.to_bytes(2, "big"))
                patch.append(target[start])
            else:
                patch.extend(count.to_bytes(2, "big"))
                patch.extend(target[start:start + count])
            start += count

    for start, end in changed_ranges(base, target):
        for run in REPEAT.finditer(target, start, end):
            emit(start, run.start())
            emit(run.start(), run.end(), repeat=True)
            start = run.end()
        emit(start, end)
    patch.extend(b"EOF")
    if apply_ips(patch, base)[0] != target:
        raise ValueError("IPS verification failed to reproduce the English build")
    return bytes(patch)
