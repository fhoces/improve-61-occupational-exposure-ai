"""Small helpers: find the inputs, write and compare numbers at three decimals."""
import os
from decimal import ROUND_HALF_UP, Decimal


def need(folder, *names):
    """Full paths of the inputs, or a clear stop."""
    paths = [os.path.join(folder, *n.split("/")) for n in names]
    gone = [p for p in paths if not os.path.isfile(p)]
    if gone:
        raise SystemExit("Input missing:\n  " + "\n  ".join(gone) + "\nThe list of files, addresses and checksums is in inputs/SOURCES.tsv")
    return paths


def shown(x, digits=3):
    """A score as Excel and Stata show it: seven significant digits, then rounded, halves away from zero."""
    return str(Decimal(f"{float(x):.7g}").quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP))


def compare(ours, theirs, digits=3):
    """Two series with the same kind of key. Returns whether the keys agree, the number equal, the largest gap, the misses."""
    keys = set(ours.index) == set(theirs.index) and ours.index.is_unique and theirs.index.is_unique
    both = ours.index.intersection(theirs.index)
    a, b = ours[both], theirs[both]
    misses = [(k, x, y) for k, x, y in zip(both, a, b) if shown(x, digits) != shown(y, digits)]
    return {"keys": keys, "n": len(both), "equal": len(both) - len(misses), "gap": float((a - b).abs().max()), "misses": misses}


class Log:
    def __init__(self):
        self.lines, self.results = [], []

    def say(self, s):
        print(s)
        self.lines.append(s)

    def check(self, name, passed, detail, main=False):
        """main=True: part of the match rule fixed before the first run, or a wrong version that must fail it."""
        self.results.append((name, bool(passed), main))
        self.say(f"[{'passed' if passed else 'FAILED'}] {name}: {detail}")

    def write(self, path):
        """The last lines: the main result first, then the other checks. The exit code follows the main result only."""
        main = [n for n, ok, m in self.results if m and not ok]
        side = [n for n, ok, m in self.results if not m and not ok]
        others = sum(not m for _, _, m in self.results)
        self.say("MAIN RESULT, the match rule and the wrong versions that must fail it: " + ("failed: " + "; ".join(main) if main else "passed"))
        self.say(f"OTHER CHECKS: {others - len(side)} of {others} passed" + ("; not passed: " + "; ".join(side) if side else ""))
        with open(path, "w") as f:
            f.write("\n".join(self.lines) + "\n")
        return 1 if main else 0
