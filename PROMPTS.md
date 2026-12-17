# BWA epic prompts

## Deliver or resume an epic

Start a new session with **`datatradr-pm`**. Once the [PM profile](roles/datatradr-pm/AGENTS.md) is installed and [verified](DELIVERY_MODEL.md#workflow-acceptance-criteria), the user needs only the epic request. PM handles the board and the team.

**Start**

> Own and deliver BWA epic `<key and name>` from `<approved scope or link>` through verified staging. `<Limits or exceptions, if any.>`

**Resume in a new session**

> Resume BWA epic `<key or tracker ID>`. Recover the existing work from Kanban and continue the next eligible task.

**Status only**

> Where is BWA epic `<key or tracker ID>`? Show verified outcomes, current work, release status, blockers and next action. Do not change anything.

A delivery instruction covers ordinary in-scope work. PM creates or reuses one tracker and its tasks using its authorized board access or a verified automatic writer, verifies the saved IDs and follows the work to completion. No second approval of plans, individual features or routine continuation. If a board request fails, distinguish unconfirmed work from saved tasks. Check for partial results before retrying. A status request never starts or changes work.

[Feature commits and epic releases](DELIVERY_MODEL.md#feature-commits-and-epic-releases) apply to application work. Multiple feature commits can share one whole-epic PR into `staging`. For multiple repositories, link one such PR per changed repository as a single release. Test locally before merge. Keep independent review and protected human merge and deployment decisions. Verify the running staging build after rollout.

## Epic-specific prompts

Use the shared prompt above. Add the following instructions only for the selected epic.

| Epic | Prompt |
| --- | --- |
| E01 · User Journeys | [Example criterion](#e01-example) |
| E02 · Subscription and Free Trial | Pending |
| E03 · Admin Journeys | Pending |
| E04 · Admin Controls | Pending |

## E01 example

Example outcome for [E01](BOOT.md#e01--user-journeys), if approved. This example does not authorize starting or resuming work. Preserve existing assignments, evidence, checkpoints and holds.

> A signed-in user who clears their last holding must still have an empty personal portfolio after visiting the profile, refreshing and signing in again. Show add and import controls. Opening the guest demo must show sample positions without inserting any into the personal portfolio. Preserve other users' holdings. Verify the [pilot safeguards](DELIVERY_MODEL.md#enable-or-revert) and record the local result, staging evidence, independent verdict, elapsed time and any human interventions on the same card. Keep other E01 criteria visible and separate from this result.
