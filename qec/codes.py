"""Stabilizer codes as Pauli strings, with syndrome decoding by lookup table."""

from itertools import combinations, product

# code name -> (generators, logical X, logical Z)
_CODES = {
    "repetition-3": (["ZZI", "IZZ"], "XXX", "ZII"),
    "rotated-surface-3": (
        [
            "XXIXXIIII",
            "IIIIXXIXX",
            "IXXIIIIII",
            "IIIIIIXXI",
            "IZZIZZIII",
            "IIIZZIZZI",
            "ZIIZIIIII",
            "IIIIIZIIZ",
        ],
        "XIIXIIXII",
        "ZZZIIIIII",
    ),
}

_PAULIS = "IXYZ"


def _code(code):
    try:
        return _CODES[code]
    except (KeyError, TypeError):
        raise ValueError(
            f"unknown code {code!r}; expected one of: {', '.join(_CODES)}"
        ) from None


def _validate(code, pauli, role="Pauli string"):
    n = len(_CODES[code][0][0])
    if not isinstance(pauli, str):
        raise ValueError(f"{role} must be a string, got {type(pauli).__name__}")
    if len(pauli) != n:
        raise ValueError(f"{role} {pauli!r} has length {len(pauli)}, expected {n}")
    bad = sorted(set(pauli) - set(_PAULIS))
    if bad:
        raise ValueError(f"{role} {pauli!r} contains invalid character(s): {''.join(bad)}")
    return pauli


def _anticommutes(a, b):
    return sum(x != "I" and y != "I" and x != y for x, y in zip(a, b)) % 2 == 1


def _syndrome_of(generators, pauli):
    return [1 if _anticommutes(pauli, gen) else 0 for gen in generators]


def _multiply(a, b):
    out = []
    for x, y in zip(a, b):
        if x == "I":
            out.append(y)
        elif y == "I" or x == y:
            out.append("I" if y != "I" else x)
        else:
            out.append(next(p for p in "XYZ" if p not in (x, y)))
    return "".join(out)


def _vector(pauli):
    n = len(pauli)
    xbits = zbits = 0
    for i, p in enumerate(pauli):
        if p in "XY":
            xbits |= 1 << i
        if p in "YZ":
            zbits |= 1 << i
    return xbits | (zbits << n)


def _in_span(generators, pauli):
    basis = {}
    for gen in generators:
        v = _vector(gen)
        while v:
            pivot = v.bit_length() - 1
            if pivot in basis:
                v ^= basis[pivot]
            else:
                basis[pivot] = v
                break
    v = _vector(pauli)
    while v:
        pivot = v.bit_length() - 1
        if pivot not in basis:
            return False
        v ^= basis[pivot]
    return True


def _errors_by_weight(n):
    yield "I" * n
    for i in range(n):
        for p in "XYZ":
            yield "I" * i + p + "I" * (n - i - 1)
    for i, j in combinations(range(n), 2):
        for p, q in product("XYZ", repeat=2):
            chars = ["I"] * n
            chars[i], chars[j] = p, q
            yield "".join(chars)


def stabilizers(code):
    """Return the stabilizer generators of `code` as a list of Pauli strings."""
    return list(_code(code)[0])


def syndrome(code, error):
    """Bit i is 1 iff `error` anticommutes with generator i of `code`."""
    generators, _, _ = _code(code)
    _validate(code, error, "error")
    return _syndrome_of(generators, error)


def decode(code, syndrome):
    """Minimum-weight correction (lookup over errors of weight <= 2) for a syndrome."""
    generators, _, _ = _code(code)
    bits = list(syndrome)
    if len(bits) != len(generators) or any(bit not in (0, 1) for bit in bits):
        raise ValueError(
            f"syndrome must be {len(generators)} bits (0/1), got {syndrome!r}"
        )
    lookup = {}
    for error in _errors_by_weight(len(generators[0])):
        lookup.setdefault(tuple(_syndrome_of(generators, error)), error)
    correction = lookup.get(tuple(bits))
    if correction is None:
        raise ValueError(f"syndrome {bits} matches no error of weight <= 2")
    return {"correction": correction}


def decode_check(code, error):
    """Decode `error`; report its syndrome, the correction, and whether the
    residual (error x correction) is a logical operator rather than a stabilizer."""
    generators, _, _ = _code(code)
    _validate(code, error, "error")
    syn = _syndrome_of(generators, error)
    correction = decode(code, syn)["correction"]
    residual = _multiply(error, correction)
    return {
        "syndrome": syn,
        "correction": correction,
        "logical_error": not _in_span(generators, residual),
    }
