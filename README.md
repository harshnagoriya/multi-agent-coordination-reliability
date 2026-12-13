# Multi-agent coordination reliability

[![Verify research artifacts](https://github.com/harshnagoriya/multi-agent-coordination-reliability/actions/workflows/verify.yml/badge.svg)](https://github.com/harshnagoriya/multi-agent-coordination-reliability/actions/workflows/verify.yml)

[**Read the author manuscript (PDF)**](paper/coordination.pdf) · [Paper citation](paper/citation.bib) · [Research page](https://harshnagoriya.dev/research.html#coordination)

*Coordination Reliability in LLM Multi-Agent Systems: Progress, Failure Detection, Recovery, and Termination*  
Sushma Chowdary Mallampati and Harsh Sanjaykumar Nagoriya  
International Journal of Imaging and Robotics · In press

The public manuscript omits the authors’ postal addresses. The survey motivates this companion implementation. The simulation and CSV results were created separately after acceptance.

## Run locally

Use CPython 3.12 from the root of the repository. No external packages, network access or API keys are needed.

```sh
python3 -m unittest -v
python3 reproduce.py
git diff --exit-code -- results
```

## Does activity mean the workflow is moving forward?

In Section 7.5, T1 and T2 must pass validation before T3 can finish. T1 is already valid. Workers B and C keep passing T2 back and forth. The [seven-event trace](results/trace.csv) shows zero validated advances in the first four events. Reassigning T2 to D and validating T2 and T3 then gives two advances in three events.

[The monitor](coordination.py) checks ownership, the validated frontier and outstanding deliveries. The [tests](test_coordination.py) include a case where every task passes but a message remains in flight.

The new [policy sweep](results/policies.csv) crosses three workloads, three monitoring policies, thresholds of 1–8 observations, horizons of 1–16 observations and reassignment budgets of zero or one. This produces 2,304 cases. A zero budget escalates on detection. A successful reassignment and subsequent validation are stipulated in this model.

| Workload | Activity alone | Stall threshold | Threshold plus repeated owner |
| --- | ---: | ---: | ---: |
| Cyclic handoff | 0 | 100 | 99 |
| Finite delegation chain | 256 | 156 | 256 |
| Silent worker | 0 | 100 | 0 |

Each cell counts completions out of 256 configurations. A repeated owner separates cycles from long but finite chains. A silent worker produces no such evidence. Timeout observations count as events for the threshold policy. A threshold of one can fire before the first repeated owner.

The simulator assumes a known task graph and one blocked branch. The horizon limits observations before recovery. A finite chain completes at its horizon even without intervention. The totals describe the grid, not production frequencies or model performance.

The [checksum manifest](SHA256SUMS) covers the tracked files other than itself. The workflow verifies the manifest before and after regenerating the outputs.
