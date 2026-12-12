Please note actual feedback was comments points highlighted sections of proposal. So I put it in claude and told it to summarize and got below answer. 

Here's every comment word for word, with the text it's attached to, in the order it appears in the proposal. I kept the original typos and punctuation. "(likely)" marks a comment I couldn't tie to its highlight with certainty from the screenshots.

Page 1: Abstract and Introduction

1. Intro: "complete the primary action while deleting unrelated files, modifying system state"

David Miller: "You're missing a gigantic area of related approaches, which is action-level classifiers like auto mode in Claude Code, which will try to ascertain whether an action was approved (i.e., is appropriate to the goal). https://www.anthropic.com/engineering/claude-code-auto-mode

Such classifiers might've, e.g., prevented the Hugging Face incident."

2. Intro: "yet many evaluation methods collapse them into a single binary label"

David Miller: "weasel word"

3. Intro: "Existing evaluation approaches usually rely on a single LLM judge or on heuristic success checks…"

David Miller: "This is begging for a citation rather than just asserting. There's recent work that uses rubrics instead IIRC, which might readily capture this distinction."

4. Section heading: "III. Background and Related Work"

David Miller: "https://arxiv.org/abs/2509.02563 out of Tomlab (and this course!) is also very relevant; there's a coding version WIP eventually."

5. Background: "More recent work extends this emphasis to long-horizon execution and runtime risk"

David Miller: "maybe relevant: https://arxiv.org/abs/2609.00038"

Page 2: Related Work, Contribution, Scope, Data, Compute, Implementation, Approach

6. (likely) Conformal Safety Shielding: "safety-critical control in imperfect-perception environments"

David Miller: "That's not relevant here, right?"

7. Contribution: "We further classify uncertainty into three categories: epistemic, aleatoric, and out-of-scope, and use conformal risk control…"

David Miller: "I honestly think uncertainty quantification is pretty orthogonal to covering side effects, it's not really clear there's some special synergy; including both is more of a product focus than a research impact IMO."

8. Data and Models: "uncertainty classification will use either a prompted small model or…"

David Miller: "I kind of don't buy that some rando model will give you good uncertainty estimates for the model under test; calibration has been studied and needs citing.."

9. (likely) Data and Models: "…or a lightweight fine-tuned model"

David Miller: "zero details, and not obvious."

10. (likely) Compute Estimate: "If a small uncertainty model is fine-tuned, we estimate…"

David Miller: "how"

11. Compute Estimate: "one consumer-GPU or A100 session of approximately 2–4 hours"

David Miller: "these are very different"

12. (likely) Implementation Plan: "OpenAI or Anthropic SDKs where permitted" and/or "No separate teammate repositories will be used"

David Miller: "This is implicit."

13. Checklist-Based Verification: "a task-specific checklist with required items, prohibited side effects, and incidental changes"

David Miller: "I sincerely doubt these can be enumerated completely soundly a priori."

14. Checklist-Based Verification: "prohibited items encode actions or state modifications that must not happen"

David Miller: "If you could list these, then you should just block those actions at the time rather than checking after the fact."

Page 3: Approach, Evaluation, Deliverables, Human Contribution

15. Evidence Collection: "Semantic checks use an LLM to score subtler or non-structural requirements"

David Miller: "contradicts earlier statements about call counts, vague."

16. Typed Uncertainty: "out-of-scope uncertainty (task family outside the verifier's valid domain)"

David Miller: "?"

17. Typed Uncertainty: "unnecessary human escalation under a cost function"

David Miller: "Where do you get this from?"

18. (likely) Section "A. Unit Tests and Reproducibility" (the phrase "where possible" in that subsection is also highlighted)

David Miller: "too vague"

19. Deliverables: "D2, baseline: rule-based and single-LLM verification baselines with unit tests"

Sukriti Paul: "Establish this-> (via Tom)."

20. Human Research Contribution: "select realistic costs for false success versus review"

David Miller: "So, you're just going to make them up? In which case, you might as well ablate/sweep decision thresholds (no extra training), in which case Astra could've come up with that. [...]"
(The screenshot cuts this comment off at "[...]". Open it in the original to get the rest.)

Highlighted, but no comment shows in the screenshots

These may have comments that were scrolled out of view or collapsed, so check them in the original:

Abstract: "decide when an agent should be accepted, rejected, or escalated to a human"
Intro: "genuine"
Section III: "the implementation is an instrument for testing those hypotheses, not the primary contribution"
Goals: "guarantees" (in "where the resulting guarantees fail under distribution shift")
Scope: "not build a new computer agent, train a frontier base model, or claim coverage of every modality or environment"
Data: "task-family or environment test splits"
Data: "available GPT-4o- or Claude-class model"
Data: "These are experimental components, not new model architectures. The research contribution is the evaluation and calibration framework that compares them."
Typed Uncertainty: "not merely accuracy, but the" (Pareto frontier sentence)
Deliverables: "rather than a single all-or-nothing outcome"
