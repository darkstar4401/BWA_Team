# BWA Team • Routing pilot baseline

**Decision: keep the PM-led pilot separate from the historical Everyone baseline.** The room changed to `datatradr-pm` as lead at event 1019 (2026-12-12 04:06:55 UTC). At this cut there were **0 eligible new observations** in the lead phase. This is the baseline from the live event log, not a scheduled-run receipt.

## Last 10 eligible requests before the change

- Median visible bot replies: **8**, above the pilot target of 3 or fewer. 1 of 10 individual requests drew 3 or fewer.
- Median time to first visible answer: **162.1 seconds**. Usefulness requires an independent judgment; this number measures only arrival.
- **5 of 10** discussions reached a message or round cap. They are included to avoid biasing reply counts downward.

| Criterion | Target | Status at the change |
|---|---:|---|
| Median replies | ≤3 | Baseline 8; new cohort pending |
| Correct first specialist | ≥90% | Not scored; expected responder labels needed |
| Duplicate implementation starts | 0 | Not certified by room posts |
| Unsupported completion claims | 0 | Independent evidence review required |
| Unauthorized board changes | 0 | Requires attributed board changes and permission review |
| Unauthorized staging writes | 0 | Requires independent staging audit evidence |
| Missing delivery evidence | 0 | Verify each delivery claim against the card and serving revision |

## Traceable observations

| Opening event | Time | Visible replies | First reply | Final room state |
|---:|---|---:|---:|---|
| 783 | 2026-12-12 00:22:07 UTC | 6 | 107.5 s | settled |
| 798 | 2026-12-12 00:33:30 UTC | 10 | 163.4 s | bounded |
| 820 | 2026-12-12 01:01:44 UTC | 18 | 26.4 s | bounded |
| 843 | 2026-12-12 01:14:08 UTC | 6 | 498.9 s | settled |
| 880 | 2026-12-12 01:42:34 UTC | 10 | 31.2 s | bounded |
| 904 | 2026-12-12 01:52:07 UTC | 10 | 14.4 s | bounded |
| 907 | 2026-12-12 01:52:31 UTC | 10 | 1062.0 s | bounded |
| 919 | 2026-12-12 02:03:58 UTC | 6 | 1418.4 s | settled |
| 958 | 2026-12-12 02:36:17 UTC | 6 | 160.9 s | settled |
| 967 | 2026-12-12 02:38:13 UTC | 2 | 255.4 s | settled |

Source: read-only BWA Team hosted room event log in `~/.hermes/state.db`, through event 1018, with settings event 10 in force. Only fresh human thread openings without recognized member or broadcast tags counted. Excludes scheduled posts, thread follow-ups and openings without a final room activity record. Each row counts visible member posts tied to the original discussion, including continuations. A cap is not a verified completion. No raw chat text is included.
