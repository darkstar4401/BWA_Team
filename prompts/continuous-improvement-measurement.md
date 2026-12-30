# Measure a continuous improvement cycle

What is the measurable impact of the problem or change under review? Establish the current baseline, estimate the potential effect of a proposal or assess what happened after a change, as appropriate. Give the owner enough evidence to decide whether to proceed, retain, refine or revert the change.

Use the current assignment and existing evidence to identify the intended outcome, baseline, scope and observation window. Reuse prior findings where they still apply. Choose the sources, methods and calculations independently.

## What to measure and why

- **Outcome and quality.** How often was the intended outcome verified? What improved, stayed the same or got worse? Check whether faster delivery or lower cost came at the expense of verification, reliability or other work.
- **Rework and effort.** Which work had to be repeated, why, and how much was avoidable? Distinguish necessary verification from repeated effort. Include human intervention and resource costs where measurable.
- **Delay and capacity.** Which waits actually delayed the outcome or displaced other eligible work? Separate active effort from elapsed time. Distinguish reviewer capability, external dependencies and protected decisions. Account for overlaps.
- **Attribution.** What would likely have happened without the change? Identify other explanations. Separate observed effects from estimated savings and state the limits of each claim.
- **Comparability.** Which cases have comparable starting conditions, scope and acceptance standards? Report sample sizes, observation windows and the age of unfinished work. Keep historical reconstruction, controlled replay and live results separate.

## Required output

Return a concise Markdown report and a matching machine-readable JSON companion covering the same nine sections.

1. Executive findings with quantified results and confidence.
2. Per-case attribution and evidence table.
3. Aggregate rework, effort, cost and delay measurements.
4. Critical-path analysis with overlapping intervals reconciled.
5. Ranked causes of avoidable work.
6. Counterfactual assessment of the proposed or applied change.
7. Like-for-like comparison matrix.
8. Evidence gaps and the minimum observations needed to close them.
9. Recommended baseline metrics for subsequent cycles.

Include source references, event identifiers, timestamps, starting revisions, units, denominators and calculation methods where applicable so others can reproduce the findings. Keep unknown values distinct from zero. Explain any inapplicable section.

Conclude with **complete**, **partially complete** or **open** for the measurement question. State what the evidence supports and what remains unverified. A completed analysis can find no benefit or a regression.

## Boundaries

Use authorized evidence in read-only mode. Produce only the report and its JSON companion. Preserve operational state. Complete every independently answerable measurement even when other evidence is missing.
