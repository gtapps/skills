---
name: t3-delegate-plan-review
description: Request a fresh adversarial plan critique in T3. With --verify, check factual claims before correcting the plan. No implementation or approval.
argument-hint: "[--verify] [plan] [with @model]"
---

# Independent design or handoff review

Resolve the intended plan from an explicit file or concrete draft. Preserve its exact bytes and identify the revision and repository. For issue work request a fresh child in that issue thread. Use [t3-delegate](../t3-delegate/SKILL.md) from elsewhere or for cross-provider or isolated reviews. Otherwise use a fresh native reviewer when supported. Honor the requested model and effort. A review role is not a read-only sandbox. Stop if required controls cannot be enforced. Never send planning history, earlier critiques or desired answers. Include the verbatim plan last, with this brief:

> Read the repository without editing. Try to disprove the diagnosis and design a simpler solution at the layer that owns the behavior. Challenge duplicated orchestration. Cite real paths and lines and label external assumptions unverified. Return six sections covering premise, problems, best design, tradeoffs, exact files and regression tests, and verdict.

Follow the native completion mechanism. Reject failed, stale, empty or partial results. Attribute the critique. Without --verify return it without edits.

With --verify separate judgments from testable claims. Use review-findings against current code and the reviewed plan. Show confirmed and partial findings, refutations with evidence, open claims and attributed judgments. Recheck the plan revision before editing. Apply only verified corrections to an authorized live draft, with corrected fixes for partial findings. For pasted or protected plans return suggestions. Route decision changes to the owner. Never approve the plan or exit plan mode.
