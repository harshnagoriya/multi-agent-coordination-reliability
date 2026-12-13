from itertools import product
from pathlib import Path
import csv
from coordination import simulate


def rows():
    for case, policy, threshold, horizon, budget in product(
            ("cycle", "chain", "silence"), ("activity", "threshold", "structural"),
            range(1, 9), range(1, 17), (0, 1)):
        state, signal, log = simulate(case, threshold, policy, horizon, budget)
        yield (case, policy, threshold, horizon, budget, signal, state.recoveries,
               int(state.escalated), int(state.finished), len(log))


def write(name, header, data):
    out = Path(__file__).resolve().parent / "results"
    out.mkdir(exist_ok=True)
    with (out / name).open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(data)


if __name__ == "__main__":
    _, _, example = simulate("cycle", 4, "structural", 4)
    write("trace.csv", "event action owner no_progress cycle validated finished", example)
    write("policies.csv", "case policy threshold horizon budget signal recoveries escalated finished events", rows())
