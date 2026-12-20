# BWA epic prompts

## Deliver or resume an epic

Use the applicable [repository agent](README.md#roster). A single approved delivery instruction per participating repository covers the ordinary work needed to deliver that repository's portion, including newly discovered stories. The agents use the same epic key and tracker; no user relay or functional-role handoff.

**Start**

> Own and deliver the portion of BWA epic `<key and name>` in your repository, from `<approved pinned scope or link>` through verified staging. Reconcile existing tracker `<ID if known>`. `<Limits or exceptions, if any.>`

**Resume**

> Resume BWA epic `<key or tracker ID>` in your repository. Reconcile the existing work and continue the next eligible action.

**Status only**

> Where is BWA epic `<key or tracker ID>` for your repository? Show verified outcomes, open work, concrete cross-repository dependencies, release status and next action. Do not change anything.

Resolve routine questions, implement and verify directly; no second approval of plans, features or ordinary continuation. Report only meaningful exceptions using the established tracker and brief. Agents coordinating a cross-repository contract record both owners and compatible revisions on the same epic. See [delivery](DELIVERY_MODEL.md#feature-commits-and-epic-releases).

## Epic-specific prompts

Use the shared prompt above. Add the following only for the selected epic:

| Epic | Prompt |
| --- | --- |
| E01 · User Journeys | [Example criterion](#e01-example) |
| E02 · Subscription and Free Trial | Pending |
| E03 · Admin Journeys | Pending |
| E04 · Admin Controls | Pending |

## E01 example

Example from [E01](BOOT.md#e01--user-journeys), not authorization to start or resume work. Preserve the approved scope, existing cards, evidence and holds.

> A signed-in user who clears their last holding must still have an empty personal portfolio after visiting the profile, refreshing and signing in again. Show add and import controls. Opening the guest demo must not insert sample positions into a personal portfolio. Preserve other users' holdings. Each repository agent owns the implementation and tests within its repository; verify the joint journey on the intended serving revisions before closing the criterion. Record local, staging and required independent review evidence, elapsed time and human interventions on the same tracker.
