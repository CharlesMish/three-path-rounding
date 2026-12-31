"""Check the illustrated switch on page 13 of Strict-Three-Sinks.pdf.

The start is the abstract interface from the paper, with just the rows
listed below. A row records (red wire, first blue wire, second blue wire).
Blue identities can be exchanged. Every vertex is processed as a whole.
This checks the worked example only. Python 3.9+, standard library.
"""
from itertools import product


def row(red, blue, other):
    return red, *sorted((blue, other))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def strict(loads, placement):
    require(set(placement) <= loads.keys(), "missing wire")
    red, a, b = placement
    return all(abs(2 * (red == wire) + 3 * ((a == wire) + (b == wire)) - k) < 3
               for wire, k in loads.items())


def step(loads, histories, incoming, outgoing):
    require(sum(loads[i] for i in incoming) == sum(outgoing.values()),
            "reference load is not conserved")
    new = {i: k for i, k in loads.items() if i not in incoming}
    require(not (new.keys() & outgoing.keys()), "wire name reused")
    new.update(outgoing)
    result = set()
    for hist in histories:
        choices = [tuple(outgoing) if i in incoming else (i,) for i in hist[-1]]
        for placement in product(*choices):
            if strict(new, placement):
                result.add(hist + (row(*placement),))
    return new, result


def main():
    loads = dict(H=5, t=1, q=1, i=1)
    starts = {row("t", "H", "H"),              # good at t
              row("t", "H", "q"), row("q", "H", "t")}  # reciprocal arrows
    starts.update(row("H", "H", v) for v in "tqi")      # all mixed rows
    require(all(strict(loads, r) for r in starts), "illegal starting row")
    loads, histories = step(loads, {(r,) for r in starts}, "H", dict(F=3, x=2))
    # Releasing F to the active side leaves every placement unchanged.
    loads, histories = step(loads, histories, "F", dict(j=1, diagonal=2))
    loads, histories = step(loads, histories, {"diagonal", "i"}, dict(G=3))
    require(loads == dict(G=3, j=1, q=1, x=2, t=1), "wrong output loads")

    def on(placement, wire):
        r, b, c = placement
        return "R" * (r == wire) + "B" * ((b == wire) + (c == wire))

    witnesses = {(before, on(mid, "diagonal"), on(mid, "j"), after)
                 for _, before, mid, after in histories}
    # The six printed lines, followed by the nonpassive witness for q.
    requested = [
        (row("F", "F", "i"), "R", "B", row("G", "G", "j")),
        (row("F", "x", "i"), "R", "",  row("G", "G", "x")),
        (row("F", "x", "i"), "",  "R", row("j", "G", "x")),
        (row("x", "F", "i"), "",  "B", row("x", "G", "j")),
        (row("F", "F", "t"), "R", "B", row("G", "t", "j")),
        (row("F", "F", "t"), "B", "R", row("j", "t", "G")),
        (row("x", "F", "q"), "B", "",  row("x", "G", "q")),
    ]
    for i, witness in enumerate(requested, 1):
        require(witness in witnesses, f"missing witness {i}")
    require(all(len(d) <= 1 for _, d, _, _ in witnesses), "shared diagonal")
    # Blue plus red on the diagonal gives error exactly three.
    require(not strict({"diagonal": 2, "x": 2}, row("diagonal", "diagonal", "x")),
            "equality passed a strict test")
    print("PASS  All six illustrated rows and the choice for q are attainable.")
    print("PASS  No strict placement shares the diagonal.")


if __name__ == "__main__":
    main()
