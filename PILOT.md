# R&D and onboarding pilot

## Industrial decision

A computational chemistry team has an inexpensive scan and can afford a limited number of high-level single-point calculations. The decision is which geometries to label and whether interpolation meets the team's error target. Start with a completed project whose full references can be hidden for evaluation. Obtain the dataset owner's permission, specify units and methods, and choose acceptance thresholds before seeing model output.

Compare uniform sampling, variance selection and the team's current approach at equal reference budgets. Also record baseline-computation cost, candidate-selection overhead, failed jobs, reference wall time and largest local error near decision-critical geometries. Score on a locked set of unselected geometries. A second scan from a different system tests transfer. For a live pilot, run only the selected expensive labels and a separately budgeted independent audit. Decisions about dynamics or forces require corresponding reference observables.

## Measure the 90% onboarding target

Start both paths at the same task brief on equivalent clean machines. Path A uses the lab's documented existing workflow. Path B uses this repository. Have participants recover the 12-label held-out error, identify the worst-error unit, and export a traceable report. A scorer checks the numeric answer, unit and input identity before stopping the timer. Measure browser inspection and full local recomputation as separate tasks.

Randomize order with matched alternative scans to limit learning effects, stratify by prior experience, and document network speed, software versions, install failures and assistance. Start with six newcomers to debug the protocol. For a larger study, prospectively choose a sample size based on pilot variability. Publish sample size, median times, paired differences, a bootstrap interval, completion rate, and all timeouts at a prespecified cutoff. Report savings as 100 × (1 − median new time / median comparison time). The target is 90%. No participant timing has been collected for this release.

## Discovery and adoption

The public demo links to plain-text methods, numerical CSV/JSON, source code and citation metadata. Track voluntary outcomes per release: first successful result, reproduced result in a second environment, repeat use, external issue, external PR and downstream citation. GitHub stars and forks are secondary signals. Search indexing, chatbot recommendations and commercial adoption are outside the software's control.

