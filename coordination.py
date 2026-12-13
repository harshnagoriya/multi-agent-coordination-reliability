"""Discrete events for one outstanding dependency and its downstream sink."""

from dataclasses import dataclass, field


@dataclass
class Monitor:
    threshold: int = 4
    validated: set = field(default_factory=lambda: {"T1"})
    owner: str = "B"
    route: list = field(default_factory=lambda: ["B"])
    waiting: int = 0
    in_flight: int = 0
    recoveries: int = 0
    budget: int = 1
    escalated: bool = False

    def __post_init__(self):
        if self.threshold < 1 or self.budget < 0:
            raise ValueError("Invalid threshold or budget")

    def delegate(self, worker):
        if "T2" in self.validated or self.escalated:
            raise ValueError("Inactive dependency")
        self.owner = worker
        self.route.append(worker)
        self.waiting += 1

    @property
    def cycle(self):
        return len(set(self.route)) < len(self.route)

    def diagnose(self, policy):
        if policy == "activity":
            return False
        if policy == "threshold":
            return self.waiting >= self.threshold
        if policy == "structural":
            return self.waiting >= self.threshold and self.cycle
        raise ValueError(policy)

    def recover(self):
        if "T2" in self.validated:
            raise ValueError("Task already complete")
        if self.recoveries >= self.budget:
            self.escalated = True
            return
        self.recoveries += 1
        self.owner = "D"
        self.route = ["D"]
        self.waiting = 0

    def validate(self, task, worker, evidence=True):
        if self.escalated or not evidence or task in self.validated:
            return False
        if task == "T2" and worker == self.owner:
            self.validated.add(task)
        elif task == "T3" and worker == "A" and {"T1", "T2"} <= self.validated:
            self.validated.add(task)
        else:
            return False
        self.waiting = 0
        return True

    @property
    def finished(self):
        return self.validated == {"T1", "T2", "T3"} and self.in_flight == 0 and not self.escalated


def simulate(case, threshold, policy, horizon, budget=1):
    if case not in {"cycle", "chain", "silence"}:
        raise ValueError(case)
    monitor = Monitor(threshold=threshold, budget=budget)
    log = []

    def record(action):
        log.append((len(log)+1, action, monitor.owner, monitor.waiting,
                    int(monitor.cycle), len(monitor.validated), int(monitor.finished)))

    signal = None
    for step in range(horizon):
        if case == "silence":
            monitor.waiting += 1
            record("timeout observation")
        else:
            monitor.delegate(("C", "B")[step % 2] if case == "cycle" else f"W{step}")
            record("delegate")
        if monitor.diagnose(policy):
            signal = step + 1
            monitor.recover()
            record("escalate" if monitor.escalated else "reassign")
            break
    if not monitor.escalated and (case == "chain" or monitor.recoveries):
        monitor.validate("T2", monitor.owner)
        record("validate T2")
        monitor.validate("T3", "A")
        record("validate T3")
    return monitor, signal, log
