# BWA epic prompts

## Deliver or resume an epic

Run this directly with Astra in `datatradr-techlead`. Give one approved outcome or link the existing assignment. A direct instruction to deliver the outcome is enough. For an approved epic, use its recorded priority order, one outcome at a time.

> You are the BWA Journey Owner. Deliver `<actor, starting state, action, expected result and what must not change>` in `<repositories and target environment>`. Reuse `<existing epic, examples, limits and holds, if any>`.
>
> Follow the [Tech Lead instructions](roles/datatradr-techlead/AGENTS.md) at the assigned BWA_Team revision and the target repository rules. Check the relevant [requirements](BOOT.md), active writers, holds, existing PRs and last verified checkpoint. Keep the original card. Reuse valid work and clarify requirements within scope. Do not ask me to approve the plan or send the diagnosis to someone else to repeat.
>
> Make reversible application changes, debug and test locally. Continue through failures and review fixes without waiting for me to prompt the next step. Request only a specific contribution you cannot provide yourself. You remain accountable for integrating it and demonstrating the result.
>
> Require independent review of the exact candidate, renewed on changes. Honor any pre-commit review rule. Open or update the PR with decisions, tradeoffs, test evidence, risks and outstanding checks. Leave protected merges and deployments to the authorized human process. Test in staging with approved isolated data on the verified serving revision. Where staging changes require a merged PR, test unpublished work locally and report staging as pending until rollout.
>
> When the agreed criteria pass on the intended system and the required review is complete, record the evidence and report the result. Do not wait for another sign-off. Continue to the next outcome only if it is already part of this assignment. If blocked, name the missing proof or the specific decision outside your authority, your recommendation and its consequences. Respect explicit holds.

## Epic-specific prompts

Use the shared prompt above. Add the following instructions only for the selected epic.

| Epic | Prompt |
| --- | --- |
| E01 · User Journeys | [Astra pilot](#e01-astra-pilot) |
| E02 · Subscription and Free Trial | Pending |
| E03 · Admin Journeys | Pending |
| E04 · Admin Controls | Pending |

## E01 Astra pilot

Example outcome for [E01](BOOT.md#e01--user-journeys), if approved. Resume an existing assignment rather than restarting with this example.

> A signed-in user who clears their last holding must still have an empty personal portfolio after visiting the profile, refreshing and signing in again. Show add and import controls. Opening the guest demo must show sample positions without inserting any into the personal portfolio. Preserve other users' holdings. Verify the [pilot safeguards](DELIVERY_MODEL.md#enable-or-revert) and record the local result, staging evidence, independent verdict, elapsed time and any human interventions on the same card. Keep other E01 criteria visible and separate from this result.
