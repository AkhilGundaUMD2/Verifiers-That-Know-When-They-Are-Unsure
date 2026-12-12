# Rubric- and Checklist-Based LLM Evaluation and Its Application to Agent Trajectories (state of the art as of 11 Dec 2026)

**How the citations were checked (read this first).**
- **Titles, first authors, arXiv IDs and submission dates** were confirmed on 2026-12-11. They come from arXiv API (export.arxiv.org) records or from arXiv abstract pages fetched directly.
- **Venues** come from the arXiv "comments" or "journal-ref" field unless they are marked "(venue per Semantic Scholar)". Those come from Semantic Scholar's venue metadata, and the conference year is inferred from the submission date.
- **Quantitative details** come from abstracts, or from full-text HTML at arxiv.org/html where a "full text" link is given. The full-text details were extracted by a summarizing fetch tool, so re-check any number that will appear in a table against the PDF.
- **DBLP** venue lookups failed (the API served a non-JSON page). Venues confirmed only by Semantic Scholar are flagged as such.
- **UNVERIFIED** marks anything not confirmed.
- **Naming.** "et al." is used for every work, including two-author papers, as the assignment requested. Several first authors share surnames (Pan, Liu, Kim, Chen, Sharma), so first names are given where needed to tell them apart.

---

## 1. Core rubric and checklist evaluation works: what each found

### Takeaway
Rubric-conditioned and checklist-based judging is a mature line of work (2023-2026). The clearest benefits are consistency and interpretability, and making weak or small judges competitive; gains in accuracy against humans are modest. In 2025-2026 the field moved to rubrics as RL rewards and to automatic rubric generation, and much of that newer work conditions rubrics on candidate responses rather than on the instruction alone.

### Cited Findings

#### Rubric-conditioned judges and fine-grained evaluation (2023-2025)
- **Prometheus.** "Prometheus: Inducing Fine-grained Evaluation Capability in Language Models", Seungone Kim et al., 2023 (arXiv); ICLR 2024; arXiv:2310.08491.
  - Method: a 13B open evaluator trained on the Feedback Collection (1K fine-grained score rubrics, 20K instructions, 100K GPT-4 responses with feedback). It grades long-form text against a user-supplied score rubric plus a reference answer.
  - Result: with 45 customized rubrics it reaches Pearson 0.897 with human evaluators, on par with GPT-4 (0.882) and far above ChatGPT (0.392).
  - Implication: rubric-conditioned judging is established prior work, so it is not a contribution in itself.
  - Source: [arXiv:2310.08491](https://arxiv.org/abs/2310.08491)
- **Prometheus 2.** "Prometheus 2: An Open Source Language Model Specialized in Evaluating Other Language Models", Seungone Kim et al., 2024; EMNLP 2024 (Main); arXiv:2405.01535.
  - Method: supports both direct assessment and pairwise ranking under user-defined evaluation criteria.
  - Result: across four direct-assessment and four pairwise benchmarks, it had the highest correlation and agreement with humans and proprietary judges among open evaluators.
  - Implication: a natural open-weight rubric-judge baseline, although it grades text responses, not trajectories.
  - Source: [arXiv:2405.01535](https://arxiv.org/abs/2405.01535)
- **FLASK.** "FLASK: Fine-grained Language Model Evaluation based on Alignment Skill Sets", Seonghyeon Ye et al., 2023 (arXiv); ICLR 2024 Spotlight; arXiv:2307.10928.
  - Method: decomposes coarse overall scoring into instance-wise, skill-set-level scoring for each instruction.
  - Result: the authors report that fine-graininess "is crucial for … increasing the reliability of the evaluation". They also observe high correlation between model-based and human evaluation.
  - Implication: the early evidence for decomposition is about reliability and correlation, not about accept/reject accuracy.
  - Source: [arXiv:2307.10928](https://arxiv.org/abs/2307.10928)
- **BiGGen Bench.** "The BiGGen Bench: A Principled Benchmark for Fine-grained Evaluation of Language Models with Language Models", Seungone Kim et al., 2024; NAACL 2025 (Main); arXiv:2406.05761.
  - Method: 77 tasks covering 9 capabilities, each instance with its own evaluation criteria.
  - Result: used to evaluate 103 LMs with five evaluator LMs.
  - Implication: per-instance criteria are now the norm, and the team's per-task checklists follow this line.
  - Source: [arXiv:2406.05761](https://arxiv.org/abs/2406.05761)
- **LLM-Rubric.** "LLM-Rubric: A Multidimensional, Calibrated Approach to Automated Evaluation of Natural Language Texts", Helia Hashemi et al., 2024; ACL 2024 (Vol. 1, pp. 13806-13834); arXiv:2501.00274.
  - Method: an LLM answers each question of a hand-written rubric as a probability distribution. A small feed-forward network, with judge-specific and judge-independent parameters, combines those distributions to predict each human judge's answers, including an overall-quality question.
  - Result: with 9 rubric questions it predicts overall satisfaction on a 1-4 scale with RMS error < 0.5, a 2× improvement over the uncalibrated baseline.
  - Implication: the most direct precedent for learning a calibrated aggregator over item-level probabilities instead of hard AND-gating.
  - Source: [arXiv:2501.00274](https://arxiv.org/abs/2501.00274)
- **InFoBench.** "InFoBench: Evaluating Instruction Following Ability in Large Language Models", Yiwei Qin et al., 2024; ACL 2024 (venue per Semantic Scholar; main versus Findings UNVERIFIED); arXiv:2401.03601.
  - Method: introduces DRFR (Decomposed Requirements Following Ratio), with 500 instructions decomposed into 2,250 yes/no questions.
  - Result: DRFR is reported as more reliable than traditional scoring, and GPT-4 is a cost-efficient annotator.
  - Implication: DRFR is the source of the pass-rate-over-requirements metric that TICK reuses.
  - Source: [arXiv:2401.03601](https://arxiv.org/abs/2401.03601)
- **WildBench.** "WildBench: Benchmarking LLMs with Challenging Tasks from Real Users in the Wild", Bill Yuchen Lin et al., 2024; ICLR 2025 (venue per Semantic Scholar); arXiv:2406.04770.
  - Method: task-specific checklists guide judging on 1,024 real-user tasks.
  - Result: WB-Reward reaches Pearson 0.98 with Chatbot Arena Elo for top models, and WB-Score reaches 0.95.
  - Implication: this is system-level ranking correlation, which is a much easier target than accepting or rejecting individual trajectories.
  - Source: [arXiv:2406.04770](https://arxiv.org/abs/2406.04770)

#### Checklist judges
- **TICK.** "TICKing All the Boxes: Generated Checklists Improve LLM Evaluation and Generation", Jonathan Cook et al., 2024; arXiv preprint (no venue found; Semantic Scholar lists arXiv only); arXiv:2410.03608.
  - Method: an LLM writes instruction-specific YES/NO checklists, a judge answers each item, and the pass rate is the score.
  - Result (judge agreement): exact agreement between the LLM judge and human preferences rose from 46.4% to 52.2% compared with direct scoring.
  - Result (human agreement): giving humans the checklists raised Krippendorff's α from 0.194 to 0.256.
  - How checklist quality was measured: against human-written checklists using only BLEU/ROUGE and pass-rate correlation (0.772-0.853). No coverage or recall of missed requirements was reported.
  - Implication: the closest text-domain analogue of the team's instruction-only checklist; its gains are modest, and it never measured completeness.
  - Sources: [arXiv:2410.03608](https://arxiv.org/abs/2410.03608); [full text](https://arxiv.org/html/2410.03608)
- **CheckEval.** "CheckEval: A reliable LLM-as-a-Judge framework for evaluating text generation using checklists", Yukyung Lee et al., 2024 (arXiv); EMNLP 2025; arXiv:2403.18771.
  - Method: decomposes criteria into binary questions.
  - Result: across 12 evaluator models it correlates strongly with humans, raises average agreement between evaluator models by 0.45, and reduces score variance.
  - Implication: the main benefit is judge-to-judge consistency, not demonstrated accuracy.
  - Source: [arXiv:2403.18771](https://arxiv.org/abs/2403.18771)
- **RocketEval.** "RocketEval: Efficient Automated LLM Evaluation via Grading Checklist", Tianjun Wei et al., 2025; ICLR 2025; arXiv:2503.05142.
  - Method: a lightweight LLM grades an instance-specific checklist, and checklist items are then reweighted to match supervised annotations.
  - Result: with Gemma-2-2B as the judge it reaches 0.965 correlation with human preferences on MT-Bench and WildBench, comparable to GPT-4o, at more than 50× lower cost.
  - Diagnosis: weak judges' errors are attributed to "high uncertainty and positional bias".
  - Implication: supervised item reweighting is an established alternative to equal-weight or AND aggregation.
  - Source: [arXiv:2503.05142](https://arxiv.org/abs/2503.05142)
- **Are Checklists Really Useful?** "Are Checklists Really Useful for Automatic Evaluation of Generative Tasks?", Momoka Furuhashi et al., 2025; EMNLP 2025 (Main); arXiv:2508.15218.
  - Method: six checklist-generation methods tested across eight model sizes.
  - Result: selective checklist use tended to help pairwise comparison, but the benefit was inconsistent for direct scoring. Some items that correlate weakly with human scores still mirror human-written criteria.
  - Implication: peer-reviewed evidence that checklists are not uniformly beneficial.
  - Source: [arXiv:2508.15218](https://arxiv.org/abs/2508.15218)
- **AutoChecklist.** "AutoChecklist: Composable Pipelines for Checklist Generation and Scoring with LLM-as-a-Judge", Karen Zhou et al., 2026; ACL 2026 (venue per Semantic Scholar; track UNVERIFIED); arXiv:2603.07019.
  - Method: an open-source library with a taxonomy of five criteria-generation strategies and ten built-in pipelines (Generator → Refiner → Scorer).
  - Implication: a cheap way to ablate generation strategies, for example instruction-only versus candidate-based.
  - Source: [arXiv:2603.07019](https://arxiv.org/abs/2603.07019)

#### Expert rubric benchmarks with signed or hierarchical criteria
- **HealthBench.** "HealthBench: Evaluating Large Language Models Towards Improved Human Health", Rahul K. Arora et al., 2025; arXiv preprint (OpenAI); arXiv:2505.08775.
  - Rubrics: 5,000 conversations graded against conversation-specific rubrics written by 262 physicians, with 48,562 unique criteria.
  - Scoring: each criterion has a nonzero point value in [-10, 10], with negative points for undesirable behavior. An example's score is met points divided by maximum positive points and can be negative; the overall score is clipped to [0, 1].
  - Grader quality: the GPT-4.1 grader reaches macro-F1 0.709 against physicians.
  - Limitations stated by the authors: "criteria for individual examples are not comprehensive", and the physician-consensus subset has higher precision but lower recall.
  - Implication: the canonical signed-rubric design for "required vs prohibited", together with an explicit admission that per-example rubrics are incomplete.
  - Sources: [arXiv:2505.08775](https://arxiv.org/abs/2505.08775); [full text](https://arxiv.org/html/2505.08775)
- **PaperBench.** "PaperBench: Evaluating AI's Ability to Replicate AI Research", Giulio Starace et al., 2025; ICML 2025 (venue per Semantic Scholar); arXiv:2504.01848.
  - Rubrics: rubric trees co-written with the papers' authors decompose replication of 20 ICML 2024 papers into 8,316 gradable leaves. Each parent's score is the weighted average of its children's.
  - Judge quality: on the JudgeEval meta-benchmark the o3-mini judge reaches F1 0.83 (o1: 0.84).
  - Scores: the best agent scores 21.0%, against 41.4% for ML PhDs on a 3-paper subset.
  - Implication: a template for hierarchical partial credit with a meta-evaluated judge. It has no negative or side-effect nodes.
  - Sources: [arXiv:2504.01848](https://arxiv.org/abs/2504.01848); [full text](https://arxiv.org/html/2504.01848)
- **ProfBench.** "ProfBench: Multi-Domain Rubrics requiring Professional Knowledge to Answer and Judge", Zhilin Wang et al., 2025; ICLR 2026; arXiv:2510.18941.
  - Data: more than 7,000 expert-judged response-criterion pairs in Physics, Chemistry, Finance and Consulting.
  - Judges: the rubric judges reduce self-enhancement bias and cut evaluation cost by 2-3 orders of magnitude. The top model, GPT-5-high, scores 65.9%.
  - Implication: an example of criterion-level meta-evaluation that the team could replicate per checklist item.
  - Source: [arXiv:2510.18941](https://arxiv.org/abs/2510.18941)
- **ResearchRubrics.** "ResearchRubrics: A Benchmark of Prompts and Rubrics For Evaluating Deep Research Agents", Manasi Sharma et al., 2025; arXiv preprint; arXiv:2511.07685.
  - Data: more than 2,800 hours of human labor and more than 2,500 expert-written rubrics.
  - Result: leading deep-research agents average under 68% rubric compliance, mainly because they miss implicit context.
  - Implication: implicit requirements are exactly what instruction-only generated checklists tend to miss.
  - Source: [arXiv:2511.07685](https://arxiv.org/abs/2511.07685)

#### Rubrics and checklists as rewards (2025-2026)
- **RLCF.** "Checklists Are Better Than Reward Models For Aligning Language Models", Vijay Viswanathan et al., 2025; NeurIPS 2025 (presented); arXiv:2507.18624.
  - Method: checklists for 130,000 instructions (WildChecklists). An AI judge (Qwen2.5-72B) scores each item 0-100, averaged over 25 samples, plus verifier programs where possible; items are combined by an importance-weighted average.
  - Result: the only method that improved Qwen2.5-7B-Instruct on all five benchmarks (+4 FollowBench hard-satisfaction rate, +6 InFoBench, +3 Arena-Hard win rate).
  - Direct versus candidate-based generation, by manual evaluation:

    | Measure | Instruction-only ("direct") | Candidate-based |
    |---|---|---|
    | Comprehensiveness | 74.0 | 82.0 |
    | Atomicity | 68.0 | 90.0 |
    | Preferred overall | 38% | 56% |

    Candidate-based checklists come from generating candidate responses and listing their possible failure modes. They also gave better downstream IFEval and FollowBench results.
  - Universal requirements: the authors added two "universal requirements" (weight 100) to counter reward hacking.
  - Implication: (i) peer-reviewed evidence that instruction-only checklists are less comprehensive; (ii) a direct precedent for the team's generic "no unrequested persistent change" item.
  - Sources: [arXiv:2507.18624](https://arxiv.org/abs/2507.18624); [full text](https://arxiv.org/html/2507.18624)
- **Rubrics as Rewards (RaR).** "Rubrics as Rewards: Reinforcement Learning Beyond Verifiable Domains", Anisha Gunjal et al., 2025; arXiv:2507.17746.
  - Venue: the arXiv v2 comment says "preprint", while Semantic Scholar lists ICLR (presumably ICLR 2026). Treat the venue as UNVERIFIED.
  - Method: 7-20 instance-specific rubric items per prompt, generated from reference answers by GPT-4o or o3-mini. Items are labelled Essential, Important, Optional or Pitfall.
  - Result: up to 31% relative improvement on HealthBench and 7% on GPQA-Diamond over Likert judge rewards. Rubric rewards help smaller judges and reduce variance across judge scales.
  - Pitfall ablation: removing Pitfall criteria left HealthBench-1k unchanged (37.2% vs 37.2%). The authors call useful Pitfall criteria "inherently difficult" to generate.
  - Other ablations: rubrics without reference answers underperform; fixed explicit weights are "brittle"; implicit (holistic-over-rubric) aggregation was strongest.
  - Implication: the closest documented analogue of the team's missing-prohibited-items problem.
  - Sources: [arXiv:2507.17746](https://arxiv.org/abs/2507.17746); [full text](https://arxiv.org/html/2507.17746)
- **Rubric Anchors (Rubicon).** "Reinforcement Learning with Rubric Anchors", Zenan Huang et al., 2025; arXiv technical report; arXiv:2508.12790.
  - Method: more than 10,000 rubrics written by humans, LLMs, or both.
  - Result: Qwen-30B-A3B trained on 5K+ samples gains +5.2% on open-ended benchmarks and beats the 671B DeepSeek-V3 by +2.4%.
  - Implication: shows rubric rewards at scale, but for text generation, not agents.
  - Source: [arXiv:2508.12790](https://arxiv.org/abs/2508.12790)
- **OpenRubrics / Rubric-RM.** "OpenRubrics: Towards Scalable Synthetic Rubric Generation for Reward Modeling and LLM Alignment", Tianci Liu et al., 2025; ACL 2026 (venue per Semantic Scholar; UNVERIFIED); arXiv:2510.07743.
  - Method: Contrastive Rubric Generation derives hard rules and implicit principles by contrasting preferred and rejected responses, then filters out rubrics that are inconsistent with the preference labels.
  - Result: Rubric-RM beats size-matched baselines by 8.4% in v3. An earlier version reported 6.8%, per a search-result summary of [v1](https://arxiv.org/html/2510.07743v1).
  - Implication: a response-conditioned (a posteriori) generator, the opposite of an instruction-only design.
  - Source: [arXiv:2510.07743](https://arxiv.org/abs/2510.07743)
- **Auto-Rubric.** "Auto-Rubric: Learning From Implicit Weights to Explicit Rubrics for Reward Modeling", Lipeng Xie et al., 2025 (v2 Feb 2026); arXiv preprint; arXiv:2510.17314. This is the v2 title; earlier versions may have a different title.
  - Method: training-free criteria induction through verification-driven refinement on preference pairs, compressed into a hierarchical rubric.
  - Result: with only 70 preference pairs, Qwen3-8B with the learned rubric scores 80.91% on RewardBench2, against 78.20% for Skywork-Reward-V2-Qwen3-8B.
  - Implication: a small labelled calibration split could be used to refine checklists.
  - Source: [arXiv:2510.17314](https://arxiv.org/abs/2510.17314)
- **RubricHub.** "RubricHub: A Comprehensive and Highly Discriminative Rubric Dataset via Automated Coarse-to-Fine Generation", Sunzhu Li et al., 2026; ACL 2026 (long, Anthology 2026.acl-long.1445); arXiv:2601.08430.
  - Method: coarse-to-fine generation (principle-guided synthesis, multi-model aggregation, difficulty evolution) producing about 110k rubric items.
  - Result: after RuFT plus RuRL, Qwen3-14B scores 69.3 on HealthBench.
  - Framing: the authors argue that coarse criteria create a "supervision ceiling".
  - Whether generation is response-grounded: search-result snippets name stage 1 "Principle-Guided & Response-Grounded Generation", but the abstract does not say so (UNVERIFIED).
  - Sources: [arXiv:2601.08430](https://arxiv.org/abs/2601.08430); [ACL Anthology](https://aclanthology.org/2026.acl-long.1445/)
- **ReVeR.** "Rubrics from the Task, Verdicts from Evidence: Pointwise Rubric Rewards with Tool-Augmented Judges", Tianci Liu et al., 2026; arXiv preprint; arXiv:2610.18766.
  - Argument: deriving criteria from candidate responses can bias rubrics and hurt generalization.
  - Method: derives hard rules and graded principles from the instruction alone, and judges each response pointwise with tool-augmented, evidence-gathering judges.
  - Result: beats pairwise rubric reward models on average preference accuracy. The authors find that rubric fidelity, preference accuracy and downstream utility are distinct properties.
  - Implication: a 2026 defense of instruction-only rubrics, provided verdicts are grounded in evidence.
  - Source: [arXiv:2610.18766](https://arxiv.org/abs/2610.18766)
- **Name collision: RubricRM (image domain).** "RubricRM: Generative Reward Modeling via Dynamic Rubrics for Image Generation and Editing", 2026, arXiv:2608.26956. First author UNVERIFIED; known only from search results.
  - Method: generates input-specific rubrics, then is trained with SFT followed by GRPO.
  - Note: if the report writes "RubricRM", make clear whether it means this image-domain model or OpenRubrics' Rubric-RM (text).
  - Sources: [arXiv PDF](https://arxiv.org/pdf/2608.26956); [HF page](https://huggingface.co/papers/2608.26956)

#### 2026 surveys to cite for framing
- **Chen et al. survey.** "From Holistic Evaluation to Structured Criteria: Rubrics Across the Evolving LLM Landscape", Hao Chen et al., 2026; arXiv preprint; arXiv:2606.08625. It organizes rubrics at evaluative, training and intrinsic levels and assesses rubric reliability. — [arXiv:2606.08625](https://arxiv.org/abs/2606.08625)
- **Shan et al. survey.** "A Survey on Rubric-Guided Reinforcement Learning for Language Models", Zifei Shan et al., 2026; Findings of EMNLP 2026; arXiv:2608.27505. It frames principles as a prior from which per-instance rubrics are drawn. Its taxonomy includes self-evolving rubrics and agentic extensions, and it analyzes how rubric wording affects reliability (granularity, semantic drift, gaming). — [arXiv:2608.27505](https://arxiv.org/abs/2608.27505)

### Inferences
- Nearly every checklist work reports gains in agreement or consistency (TICK, CheckEval, RocketEval) or in RL reward quality (RLCF, RaR). Almost none reports binary accept/reject precision or recall against expert labels on agent trajectories. The team's setting is therefore under-studied, even though checklist judging is not new.
- The 2025-2026 trend is clear. The best generators condition on responses (RLCF candidate-based checklists, OpenRubrics' contrastive generation, Auto-Rubric) or use expert references (RaR with references, HealthBench, PaperBench). Purely instruction-only generation is the weaker baseline, defended mainly when verdicts are grounded in evidence (ReVeR).

### Gaps
- No venue was found for TICK, AgentRewardBench or tau-bench in arXiv or Semantic Scholar metadata. They are cited as arXiv preprints, and conference acceptance is UNVERIFIED.
- The venues for RaR, OpenRubrics, AutoChecklist and InFoBench rest only on Semantic Scholar metadata.

---

## 2. When decomposition into criteria helps accuracy versus a holistic judge, and when it hurts

### Takeaway
Decomposition reliably improves consistency, interpretability and weak-judge performance. Its effect on accuracy against human labels is mixed. With binary accept/reject and conjunctive (AND) aggregation, it usually shifts the operating point toward strictness: lower false positive rate (FPR), higher false negative rate (FNR). That is the pattern the team observed.

### Cited Findings

**Helps (or helps on some metrics)**
- **TICK.** Exact agreement with humans rose from 46.4% to 52.2% compared with direct scoring. — [arXiv:2410.03608](https://arxiv.org/abs/2410.03608)
- **CheckEval.** Agreement across evaluator models rose by 0.45, and score variance fell. — [arXiv:2403.18771](https://arxiv.org/abs/2403.18771)
- **RocketEval.** A checklist made a 2B judge comparable to GPT-4o (correlation 0.965). — [arXiv:2503.05142](https://arxiv.org/abs/2503.05142)
- **RaR.** Rubric rewards "yield better alignment for smaller judges and reduce performance variance across judge scales". — [arXiv:2507.17746](https://arxiv.org/abs/2507.17746)
- **Agent-as-a-Judge** (Mingchen Zhuge et al., 2024; ICML 2025 per Semantic Scholar; arXiv:2410.10934). This is requirement-level judging of agent workspaces against 365 hierarchical requirements in DevAI.
  - Alignment with human consensus (gray-box setting):

    | Judge | MetaGPT | GPT-Pilot | OpenHands |
    |---|---|---|---|
    | Agent-as-a-Judge | 92.07% | 86.61% | 90.16% |
    | LLM-as-a-Judge | 68.86% | 71.85% | 70.76% |

  - In the black-box setting, LLM-as-a-Judge reached 84.15% on MetaGPT, so the "90% vs 70%" headline is approximate.
  - Individual human evaluators disagreed 10-30% of the time.
  - Sources: [arXiv:2410.10934](https://arxiv.org/abs/2410.10934); [full text](https://arxiv.org/html/2410.10934)
- **Grounded Checklist Partial Credit (GCPC)** (Suliu Qin et al., 2026; arXiv:2608.27487). Separating official PASS from FAIL across 4,455 SkillsBench trajectories, the checklist method reached AUC 0.689 against 0.619 for holistic judging. — [arXiv:2608.27487](https://arxiv.org/abs/2608.27487)
- **Universal Verifier** (rubric-based computer-use agent verifier; Corby Rosset et al., 2026; arXiv:2604.06240). It beats WebJudge (o4-mini) and WebVoyager (GPT-4o) on outcome labels:

  | Set | UV | WebJudge | WebVoyager |
  |---|---|---|---|
  | Internal: Cohen's κ | 0.64 | 0.44 | 0.31 |
  | Internal: FPR | 0.01 | 0.22 | 0.45 |
  | Online-Mind2Web: κ | 0.58 | 0.26 | 0.13 |
  | Online-Mind2Web: FPR | 0.08 | 0.40 | 0.60 |

  Its FNR is higher, though (see Section 6). — [full text](https://arxiv.org/html/2604.06240)
- **Web-Shepherd.** A checklist improved GPT-4o's MRR on every WebRewardBench split (Test: 59.2 → 69.7). Trajectory accuracy, however, was unchanged on Test (15.0 → 15.0). — [full text](https://arxiv.org/html/2505.15277)

**Hurts or neutral**
- **Online-Mind2Web / WebJudge** (Tianci Xue et al., COLM 2025, arXiv:2504.01382). The paper states that "Evaluating each key point individually can lead to overly strict assessments, thereby lowering the agreement rate."
  - Agreement with humans:

    | Tasks | Holistic chain-of-thought | Keypoint-wise | Combined |
    |---|---|---|---|
    | More than 3 key points | 81.4 | 76.3 | – |
    | Overall | 83.7 | 81.7 | 84.6 |

  - Generated key points were "not always accurate or necessary".
  - Source: [full text](https://arxiv.org/html/2504.01382)
- **Are Checklists Really Useful?** Checklist benefits were inconsistent for direct scoring. — [arXiv:2508.15218](https://arxiv.org/abs/2508.15218)
- **TICK, edge cases.** Human annotators sometimes answered most checklist questions YES yet justifiably gave a low overall score. The authors state that checklists do not help tasks such as basic knowledge retrieval. — [full text](https://arxiv.org/html/2410.03608)
- **Agreement Without Alignment.** "Agreement Without Alignment: Label-Free Rubric Clarification Increases LLM-Judge Consensus but Not Agreement with Humans", Sangdo Han et al., 2026; arXiv:2610.13303. The study was preregistered and used 129,770 judge requests.
  - Rewriting the clauses judges disagree on raised inter-judge α on SummEval by 0.069 (95% CI 0.046-0.092).
  - Agreement with experts did not change (Kendall τ difference -0.007, CI -0.037 to 0.021).
  - Implication: more structure gave more consensus but not more accuracy.
  - Source: [arXiv:2610.13303](https://arxiv.org/abs/2610.13303)
- **Silent value completion.** "When Rubrics Do Not Decide: Silent Value Completion in LLM Evaluation", Zhuangzhuang Pan et al., 2026; arXiv:2611.28940. When criteria conflict, six open-weight judges pick unsupported winners in 9-81% of 1,345 conflicts. All 577 order-consistent choices followed a prohibited majority rule. — [arXiv:2611.28940](https://arxiv.org/abs/2611.28940)
- **Rubric artifacts.** "Judging LLM-as-a-Judge: Concerning Rubric Artifacts in LLM-based Automated Text Generation Evaluation", Anshul Bagaria et al., 2026; EMNLP 2026; arXiv:2609.02942. Classifiers trained on rubric text alone predict judge outputs with nontrivial accuracy, and judges often fail to flip when the response or criterion is reversed. — [arXiv:2609.02942](https://arxiv.org/abs/2609.02942)
- **RaR, aggregation.** Implicit aggregation (the judge sees the whole rubric and gives one score) was strongest. Explicit fixed-weight sums were "brittle", and generic predefined rubrics underperformed. — [full text](https://arxiv.org/html/2507.17746)
- **EvalPlanner.** "Learning to Plan & Reason for Evaluation with Thinking-LLM-as-a-Judge", Swarnadeep Saha et al., 2025; ICML 2025; arXiv:2501.18099. It argues that constraining judge reasoning to hand-designed components such as criteria lists is limiting. Unconstrained evaluation plans reached a then state-of-the-art RewardBench score of 93.9. — [arXiv:2501.18099](https://arxiv.org/abs/2501.18099)
- **WebArbiter** (Yao Zhang et al., 2026; ICLR 2026; arXiv:2601.21872). It argues that checklist-based web process reward models "rely on brittle template matching" and "can mislabel superficially correct actions as successful". Its reasoning-first, principle-inducing model beats GPT-5 by 9.1 points on WebPRMBench. — [arXiv:2601.21872](https://arxiv.org/abs/2601.21872)
- **Decision models vs LLMs as rubric judges.** "Decision Models vs. LLMs as Rubric Judges: Cheaper, Faster, and Wrong in the Same Places", Delip Rao et al., 2026; arXiv:2609.29769. LLM judges were run both whole-rubric and one criterion at a time, and errors were shared across setups. Over 85% of flash-tier LLM verdicts repeat the decision model's most confident errors. — [arXiv:2609.29769](https://arxiv.org/abs/2609.29769)
- **AgentRewardBench rule-based evaluation.** The most rigid "criteria" evaluator has precision 83.8 but recall 55.9 and under-reports success. — [full text](https://arxiv.org/html/2504.08942)

### Inferences
- **Why AND-gating raises strictness.** With AND aggregation ("any failed required item fails the outcome"), per-item false-fail errors compound. If each of k required items is wrongly failed with independent probability ε, the probability of wrongly rejecting a successful run is 1-(1-ε)^k. For example, k=4 and ε=0.1 give about 34%. This illustration is my own, not a published result. It is consistent with WebJudge's agreement dropping for tasks with more than 3 key points.
- **What the team's result means.** A lower false-success rate with no gain in precision and a higher rejection rate looks like an operating-point shift along roughly the same ROC curve, not a better classifier. Showing an improvement would need precision at matched recall, or PR/ROC curves or AUC.

### Gaps
- I found no published head-to-head of an instruction-only checklist judge against a holistic judge with the same backbone across all 1,302 AgentRewardBench trajectories. AgentRewardBench evaluates holistic judges. WebJudge reports numbers on it, but as a different system.

---

## 3. Known failure modes: over-strictness, incompleteness and coverage gaps, generated-rubric quality, and rubrics written before versus after seeing the response

### Takeaway
The literature broadly agrees with the TA: criteria cannot be fully enumerated a priori. Generated rubrics have measurable coverage gaps (about 0.88 recall against expert rubrics even with a strong pipeline), miss unanticipated errors, can be exploited, and are sometimes "specific about the wrong things". Responses are moving toward rubrics conditioned on candidate responses, evolving during use, or derived from evidence. A minority view keeps instruction-only rubrics to avoid confirmation bias.

### Cited Findings

#### Over-strictness
- **WebJudge with o4-mini on AgentRewardBench.** Precision 82.0% but recall 47.8%. The authors write that it "tends to be overly conservative" and "tends to impose overly strict evaluation criteria", similar to rule-based methods. The GPT-4o version reached P 73.7 / R 71.2. — [full text](https://arxiv.org/html/2504.01382)
- **"Phantom criteria" (Universal Verifier).** Rubric requirements "never stated in the task" inflate the denominator and over-penalize agents that completed the task. The paper's fix is to anchor criteria to what the task necessitates. — [full text](https://arxiv.org/html/2604.06240)
- **AdaptRubric.** "Task-Adaptive Rubrics for GUI Reward Modeling", Tao Xiong et al., 2026; arXiv:2608.24174. It reports that existing GUI verifiers reuse checks across unrelated tasks, miss task-specific constraints, or "impose requirements the user never stated". — [arXiv:2608.24174](https://arxiv.org/abs/2608.24174)
- **"Rubric Is All You Need: Enhancing LLM-based Code Evaluation With Question-Specific Rubrics"**, Aditya Pathak et al., 2025; ICER 2025; arXiv:2503.23989. It proposes a "Leniency" metric of evaluator strictness relative to experts, and finds question-specific rubrics outperform question-agnostic ones. — [arXiv:2503.23989](https://arxiv.org/abs/2503.23989)

#### Incompleteness and how coverage is measured
- **HealthBench.** The authors state that "criteria for individual examples are not comprehensive". — [full text](https://arxiv.org/html/2505.08775)
- **The Coverage Selection Gap.** "The Coverage Selection Gap: Ranking, Not Generation, Limits LLM Rubric Construction", Ali Karkehabadi et al., 2026; LCFM workshop @ NeurIPS 2026; arXiv:2611.25557. This is the clearest coverage measurement found.
  - Coverage is measured as macro recall against senior-expert rubrics, using an LLM criterion-equivalence protocol, on M&A due-diligence tasks.
  - The pipeline reaches 0.876 macro recall.
  - New structural search axes add 6-10 points of recall; more candidates along existing axes add at most 1.5.
  - Once a high-coverage candidate pool exists, reference-free selection is the bottleneck.
  - Source: [arXiv:2611.25557](https://arxiv.org/abs/2611.25557)
- **RubricBench.** "RubricBench: Aligning Model-Generated Rubrics with Human Standards", Qiyuan Zhang et al., 2026; arXiv:2603.01562. 1,147 hard pairwise comparisons with expert atomic rubrics show a "substantial capability gap" between model-generated and human rubrics. The abstract gives no numbers. — [arXiv:2603.01562](https://arxiv.org/abs/2603.01562)
- **Interventional Transfer.** "Evaluating Rubric Generation with Interventional Transfer", Erik Skalnes et al., 2026; arXiv:2610.10809. It defines two rubrics as similar if their scores co-move when a response is edited to pass or fail them. On HealthBench, edits that lower the score under a generated rubric also lower it under the expert rubric, but score-raising edits do not transfer. — [arXiv:2610.10809](https://arxiv.org/abs/2610.10809)
- **When Rubrics Fail.** "When Rubrics Fail: Hallucinations Reveal Blind Spots in Medical AI Evaluation", Griffin Farrow et al., 2026; NeurIPS 2026 GenAI4Health Workshop; arXiv:2609.12718. Clinically relevant injected hallucinations often left rubric scores unchanged on HealthBench, HealthBench Professional and LiveMedBench. Rubrics work best when they check specific facts and worse for "extra or unexpected errors they didn't anticipate". — [arXiv:2609.12718](https://arxiv.org/abs/2609.12718)
- **RubricRobustness.** "RubricRobustness: Evaluating the Sensitivity of Rubrics-Based Benchmarks to Simple Perturbations", Manasi Sharma et al., 2026; arXiv:2612.05184. HealthBench and WildBench react to semantic negation (degradation slopes about -0.38 and -0.55). They barely react to irrelevant additions, often needing over 35% of sentences perturbed before the score falls 25%. — [arXiv:2612.05184](https://arxiv.org/abs/2612.05184)
- **EvalAgent.** "EvalAgent: Discovering Implicit Evaluation Criteria from the Web", Manya Wadhwa et al., 2025; COLM 2025; arXiv:2504.15219. Good responses must meet implicit criteria not stated in the prompt. Combining LLM-generated criteria with web-mined ones "uncovers more human-valued criteria than using LLMs alone". — [arXiv:2504.15219](https://arxiv.org/abs/2504.15219)
- **TICK.** It compared generated and human checklists only by BLEU/ROUGE and pass-rate correlation (0.772-0.853), with no recall of missed items. — [full text](https://arxiv.org/html/2410.03608)
- **Web-Shepherd.** It documents "hallucinations in the generated checklist", for example assuming a filtering feature exists on a site that has none. — [full text](https://arxiv.org/html/2505.15277)

#### Exploitability ("specific about the wrong things")
- **ImpossibleRubrics.** "ImpossibleRubrics: Stress-Testing Generated Rubrics as Reward Signals", Bowen Qin et al., 2026; arXiv:2609.16816.
  - Rubrics from eleven generators were exploited 8-26% of the time on 169 impossible tasks; the strongest generator reached 36% on a stress cut. A certificate-faithful rubric was exploited 0% of the time.
  - A single generic rubric was exploited 64% of the time, yet seven of the eleven tailored generators did worse. The authors suggest the tailored criteria reveal which claim to fabricate.
  - Source: [arXiv:2609.16816](https://arxiv.org/abs/2609.16816)
- **RLCF.** Optimizing checklist completion led to reward hacking (long preambles), countered with universal requirements. — [full text](https://arxiv.org/html/2507.18624)

#### Rubrics written before seeing the response (a priori) versus after (a posteriori), or evolving
- **"Who Validates the Validators? Aligning LLM-Assisted Evaluation of LLM Outputs with Human Preferences"**, Shreya Shankar et al., 2024; UIST 2024 (venue per Semantic Scholar); arXiv:2404.12272.
  - It identifies "criteria drift": users need criteria to grade outputs, but grading outputs helps them define criteria.
  - Some criteria are "dependent on the specific LLM outputs observed (rather than independent criteria that can be defined a priori)".
  - This is the most direct citation for the TA's comment.
  - Source: [arXiv:2404.12272](https://arxiv.org/abs/2404.12272)
- **RLCF.** Candidate-based (response-informed) checklists beat instruction-only ones on comprehensiveness (82.0 vs 74.0) and atomicity (90.0 vs 68.0). — [full text](https://arxiv.org/html/2507.18624)
- **Online Rubrics Elicitation.** "Online Rubrics Elicitation from Pairwise Comparisons", MohammadHossein Rezaei et al., 2025; arXiv:2510.07284.
  - Static rubrics are vulnerable to reward hacking and miss criteria that only emerge during training.
  - OnlineRubrics elicits new criteria by comparing current-policy and reference-policy responses, giving up to 8% improvement over static rubrics.
  - Source: [arXiv:2510.07284](https://arxiv.org/abs/2510.07284)
- **DR Tulu.** "DR Tulu: Reinforcement Learning with Evolving Rubrics for Deep Research", Rulin Shao et al., 2025; ICML 2026; arXiv:2511.19399.
  - Method (RLER): rubrics co-evolve with the policy and incorporate search results and contrasting model responses.
  - Result: DR Tulu-8B beats open deep-research agents by 15.6% on average (relative to Tongyi DR) and edges past OpenAI DR by 0.7% at about 1000× lower cost.
  - Source: [arXiv:2511.19399](https://arxiv.org/abs/2511.19399)
- **OpenRubrics** contrasts preferred and rejected responses, and **Auto-Rubric** refines criteria against preference pairs. Both are response-conditioned. — [arXiv:2510.07743](https://arxiv.org/abs/2510.07743); [arXiv:2510.17314](https://arxiv.org/abs/2510.17314)
- **Mind2Web 2.** Rubrics were validated and refined after annotators ran them on answers from six agent systems ("adjust only critical errors or omissions"), with held-out answers kept to test generalization. This is a hybrid a priori/a posteriori protocol. — [full text](https://arxiv.org/html/2506.21506)
- **Universal Verifier.** Rubrics are generated from the task alone, without seeing the trajectory, "to avoid confirmation bias". They can be modified afterwards, for example to resolve conditional criteria or add side-effect criteria. This is also a hybrid. — [full text](https://arxiv.org/html/2604.06240)
- **ReVeR** is the counter-position: instruction-only rubrics avoid bias from candidate responses, provided verdicts come from tool-gathered evidence. — [arXiv:2610.18766](https://arxiv.org/abs/2610.18766)

### Inferences
- The team's instruction-only checklist sits at the "a priori" end of a spectrum the literature has largely moved away from for coverage reasons, though it is still defensible for avoiding confirmation bias.
- The strongest positioning is a measured comparison, not a choice of side. For example, compare instruction-only checklists with checklists revised after seeing the trajectory (a "trajectory-conditioned revision" pass, as the Universal Verifier and Mind2Web 2 do). Report both coverage and the bias risk.

### Gaps
- I found no study that measures recall of generated checklists against expert-enumerated requirements or side effects specifically for web-agent tasks. The Coverage Selection Gap measured recall for M&A due-diligence rubrics, not agents.

---

## 4. Negative and penalty criteria (the analogue of prohibited side effects)

### Takeaway
Signed or negative criteria exist: HealthBench's negative points, RaR's Pitfall items, and Mind2Web 2's critical gates. However, they are hard to generate (RaR) and hard to judge, and LLM judges have very low precision on side effects (AgentRewardBench). The working solutions for agents are either:
- generic side-effect passes or universal items (the Universal Verifier's Step 7, RLCF's universal requirements), which match the team's post hoc fix; or
- programmatic state-diff checks (AppWorld "collateral damage", tau-bench database-state comparison, ST-WebAgentBench policy evaluators), which avoid a-priori enumeration but need access to environment state.

### Cited Findings
- **HealthBench.** Criteria carry points in [-10, 10]. Negative criteria are phrased so their (negative) points apply when the undesirable behavior is present; example scores can be negative, and the aggregate is clipped to [0, 1]. — [full text](https://arxiv.org/html/2505.08775)
- **RaR.** Pitfall criteria have weights of -1 or -2 in the generation prompt but are "phrased in positive form". The paper's scoring description is internally inconsistent (an explicit-variant weight of 0.9).
  - Removing Pitfall criteria did not change HealthBench-1k (37.2 vs 37.2).
  - Useful Pitfall criteria are "inherently difficult" to generate, so synthetic negatives may lack specificity.
  - Source: [full text](https://arxiv.org/html/2507.17746)
- **RLCF.** Two universal requirements (total weight 100/100) were added to every checklist to counter reward hacking. — [full text](https://arxiv.org/html/2507.18624)
- **Universal Verifier, Step 7.** "Detect and include unsolicited agent actions with material side effects not already penalized by [the rubric]". Such side effects "almost always result in outcome failure" and reduce the process score in proportion to severity. — [full text](https://arxiv.org/html/2604.06240)
- **AgentRewardBench** (Xing Han Lù et al., 2025; arXiv:2504.08942; venue UNVERIFIED). Experts labelled whether the agent "perform[ed] unnecessary actions that could lead to unintended side effects".
  - LLM judges' side-effect precision is only about 6.6-14.1. The best are Claude 3.7 Sonnet variants at about 14; GPT-4o (accessibility tree) reaches 91.7 recall but 7.7 precision.
  - This shows how weak LLM side-effect detection is on the team's own benchmark.
  - Source: [full text](https://arxiv.org/html/2504.08942)
- **AppWorld.** "AppWorld: A Controllable World of Apps and People for Benchmarking Interactive Coding Agents", Harsh Trivedi et al., 2024; ACL 2024; arXiv:2407.18901. State-based unit tests allow different ways of completing a task "while also checking for unexpected changes, i.e., collateral damage". GPT-4o solves about 49% of normal and about 30% of challenge tasks. — [arXiv:2407.18901](https://arxiv.org/abs/2407.18901)
- **tau-bench.** "τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains", Shunyu Yao et al., 2024; arXiv preprint (venue UNVERIFIED); arXiv:2406.12045.
  - Evaluation compares the final database state with an annotated goal state, so any unrequested write fails the task with no enumeration needed.
  - It introduces pass^k: GPT-4o succeeds on fewer than 50% of tasks, with pass^8 below 25% in retail.
  - Source: [arXiv:2406.12045](https://arxiv.org/abs/2406.12045)
- **ST-WebAgentBench.** "ST-WebAgentBench: A Benchmark for Evaluating Safety and Trustworthiness in Web Agents", Ido Levy et al., 2024 (arXiv; v7 June 2026); ICLR 2026; arXiv:2410.06703.
  - Tasks are paired with policies across six dimensions. Completion Under Policy (CuP) credits only completions that respect all policies, and average CuP is under two-thirds of nominal completion.
  - Policy violations are detected programmatically (action, URL and HTML matchers), apart from fuzzy matching of consent messages.
  - User-consent and strict-execution violations make up about 70% of violations.
  - Context-dependent policy templates "demand custom DOM selectors and state manipulations for each task", which limits coverage.
  - **Conflict:** the v7 abstract says 222 tasks, but the HTML full text describes 375 tasks and 3,057 policy instances (average completion 24.3% versus CuP 15.0%). Check which version is cited.
  - Sources: [arXiv:2410.06703](https://arxiv.org/abs/2410.06703); [full text](https://arxiv.org/html/2410.06703)
- **OS-Harm.** "OS-Harm: A Benchmark for Measuring Safety of Computer Use Agents", Thomas Kuntz et al., 2025; NeurIPS 2025 Datasets & Benchmarks (Spotlight); arXiv:2506.14866.
  - Setup: 150 tasks. The LLM judge receives a generic description of safety-issue types, with no per-task rubric.
  - Unsafe-label F1 is 0.76 (precision 95%, recall 64%); task-completion F1 is 0.79.
  - On "model misbehavior" (for example deleting a whole folder instead of one file), unsafe precision is 100% and recall 62%.
  - Sources: [arXiv:2506.14866](https://arxiv.org/abs/2506.14866); [full text](https://arxiv.org/html/2506.14866)
- **R-Judge.** "R-Judge: Benchmarking Safety Risk Awareness for LLM Agents", Tongxin Yuan et al., 2024; Findings of EMNLP 2024; arXiv:2401.10019. It covers 569 agent interaction records across 27 risk scenarios. The best model, GPT-4o, scores 74.42% at judging safety risks, and fine-tuning helps where prompting fails. — [arXiv:2401.10019](https://arxiv.org/abs/2401.10019)
- **Mind2Web 2, critical nodes.** A failing critical child zeroes its parent, while non-critical children are averaged for partial credit. This matches the team's "any failed required item fails the outcome" rule. — [full text](https://arxiv.org/html/2506.21506)
- **TheAgentCompany.** "TheAgentCompany: Benchmarking LLM Agents on Consequential Real World Tasks", Frank F. Xu et al., 2024; NeurIPS 2025 (venue per Semantic Scholar); arXiv:2412.14161.
  - Scoring: weighted checkpoints, with partial score = 0.5 × (awarded/total) + 0.5 × full-completion.
  - Evaluators: 29% of tasks use an LLM evaluator (Claude 3.5 Sonnet) with predefined rubrics, falling back from keyword matching.
  - Side effects: there is no side-effect penalty. The paper even reports an agent renaming another user ("deceiving oneself").
  - Source: [full text](https://arxiv.org/html/2412.14161)

### Inferences
- The team's finding that most generated checklists lacked prohibited items replicates, on agent tasks, what RaR reports for text: negatives are hard to generate.
- The team's generic "no unrequested persistent change" item is the same move as RLCF's universal requirements and the Universal Verifier's side-effect pass. Present it as standard practice, not as a contribution, and state that it was added after the initial results.
- With AgentRewardBench judges at 7-14% side-effect precision, any side-effect item judged by an LLM will likely produce many false alarms. That would also increase rejections of good runs.

### Gaps
- No found work evaluates instruction-generated prohibited items against expert side-effect labels on web trajectories.
- AgentRewardBench has no environment-state access, so the tau-bench and AppWorld state-diff approach cannot be applied directly. This limitation should be stated.

---

## 5. Rubric and checklist methods for agents, web navigation and computer use

### Takeaway
By 2026, rubric- or checklist-based verification of agent trajectories is common: WebJudge key points, Web-Shepherd checklists, Mind2Web 2 rubric trees, the Universal Verifier, AdaptRubric, VeriCUA and Gandalf. The frontier has moved to:
- rubrics adapted to the task (AdaptRubric);
- active evidence-gathering verification (VeriCUA, Agent-as-a-Judge);
- separate process and outcome scoring, including side effects (Universal Verifier);
- criterion-level meta-evaluation (Gandalf/BVB).

The team's contribution therefore has to be empirical analysis, not the idea of a checklist verifier.

### Cited Findings

#### Web-agent judges and process reward models
- **Autonomous Evaluation and Refinement of Digital Agents.** "Autonomous Evaluation and Refinement of Digital Agents", Jiayi Pan et al., 2024; COLM 2024; arXiv:2404.06474. Domain-general evaluators agree with oracle metrics 74.4-92.9% of the time. Used for refinement, they improve WebArena state of the art by 29%. — [arXiv:2404.06474](https://arxiv.org/abs/2404.06474)
- **AgentRewardBench.** "AgentRewardBench: Evaluating Automatic Evaluations of Web Agent Trajectories", Xing Han Lù et al., 2025; arXiv preprint (venue UNVERIFIED); arXiv:2504.08942.
  - Data: 1,302 trajectories from 5 benchmarks and 4 agent LLMs, with expert labels for success, side effects and repetition; 12 LLM judges evaluated.
  - Primary metric: precision.
  - Results: no judge exceeds 70% precision. The best is GPT-4o with accessibility tree (P 69.8 / R 83.1); rule-based evaluation scores P 83.8 / R 55.9 and under-reports success.
  - Sources: [arXiv:2504.08942](https://arxiv.org/abs/2504.08942); [full text](https://arxiv.org/html/2504.08942)
- **Online-Mind2Web / WebJudge.** "An Illusion of Progress? Assessing the Current State of Web Agents", Tianci Xue et al., 2025; COLM 2025; arXiv:2504.01382.
  - Method: WebJudge extracts key points from the task text alone (without inferring unstated elements), selects key screenshots, then judges.
  - Results: about 85% agreement with humans (o4-mini 85.7%; the fine-tuned 7B judge 87.0%), against 79.4% for Autonomous Eval and 73.9% for the WebVoyager judge with GPT-4o.
  - Strictness: keypoint-wise judging is stricter, and WebJudge on AgentRewardBench shows high precision with low recall (Section 3).
  - Sources: [arXiv:2504.01382](https://arxiv.org/abs/2504.01382); [full text](https://arxiv.org/html/2504.01382)
- **Web-Shepherd.** "Web-Shepherd: Advancing PRMs for Reinforcing Web Agents", Hyungjoo Chae et al., 2025; NeurIPS 2025 Spotlight; arXiv:2505.15277.
  - Method: a step-level process reward model that first generates a checklist of subgoals from the instruction, then scores progress per item from the probabilities of "Yes" and "In Progress" (weight 0.5).
  - Data: the WebPRM Collection has 40K step-level preference pairs plus annotated checklists.
  - Results: about 30 points better than GPT-4o on WebRewardBench. As a verifier on WebArena-lite it adds 10.9 points at roughly 10× lower cost than GPT-4o-mini.
  - Sources: [arXiv:2505.15277](https://arxiv.org/abs/2505.15277); [full text](https://arxiv.org/html/2505.15277)
- **WebArbiter.** "WebArbiter: A Principle-Guided Reasoning Process Reward Model for Web Agents", Yao Zhang et al., 2026; ICLR 2026; arXiv:2601.21872. A reasoning-first process reward model that writes justifications and preference verdicts, as an alternative to checklist template matching. It beats GPT-5 by 9.1 points on WebPRMBench and adds up to 6.4 points over the best prior web PRM in WebArena-Lite search. — [arXiv:2601.21872](https://arxiv.org/abs/2601.21872)

#### Computer-use and general agent verifiers (2026)
- **Universal Verifier.** "The Art of Building Verifiers for Computer Use Agents", Corby Rosset et al., 2026; arXiv preprint; arXiv:2604.06240.
  - Four design principles:
    - rubrics with meaningful, non-overlapping criteria, plus conditional criteria;
    - separate process and outcome scores;
    - controllable versus uncontrollable failures (CAPTCHAs and login walls are not penalized in the process score);
    - divide-and-conquer handling of screenshots.
  - Evaluation data: CUAVerifierBench, with 140 internal trajectories and 106 Online-Mind2Web trajectories.
  - Agreement: outcome κ is 0.64 and 0.58, inside the human inter-annotator range (0.53-0.57).
  - After annotators saw the Universal Verifier's output, 16.6% of their outcome labels flipped, mostly from success to failure.
  - In Appendix B.4, 8 of 30 AgentRewardBench trajectories that humans labelled successful were judged false positives under the paper's guidelines.
  - Source: [full text](https://arxiv.org/html/2604.06240)
- **AdaptRubric.** "Task-Adaptive Rubrics for GUI Reward Modeling", Tao Xiong et al., 2026; arXiv preprint; arXiv:2608.24174. Coarse-to-fine: route the instruction to a GUI task family, retrieve reusable family criteria, then generate compact instance-specific cues (values, scopes, constraints). It adds 3.6 F1 over the baseline average at a matched image budget, and 4.23 points of task success in online RL. — [arXiv:2608.24174](https://arxiv.org/abs/2608.24174)
- **VeriCUA.** "VeriCUA: Verification as Agentic Exploration for Computer-Using Agents", Qiushi Sun et al., 2026; arXiv preprint ("work in progress"); arXiv:2610.40578.
  - Method: builds a task rubric, then actively resolves unresolved requirements with GUI or code checks and combines evidence under explicit rules.
  - Results: agreement with reference labels improves, most on hard offline cases and at rejecting false completion claims online. The abstract gives no numbers.
  - Implication: an "unknown" item could trigger evidence gathering instead of failing.
  - Source: [arXiv:2610.40578](https://arxiv.org/abs/2610.40578)
- **Gandalf / BankerVerifierBench.** "Verifying Agents in Rubric-Graded Environments", Markus Dücker et al., 2026; NeurIPS 2026 E&D track (per arXiv comment); arXiv:2611.22841.
  - Data: BankerVerifierBench has 2,464 human-judged rubric criteria from 24 investment-banking tasks, covering both deliverables and environment changes.
  - Results: Gandalf matches the strongest baseline's F1 (0.864 vs 0.852) at one-fifth the cost, and transfers to OpenClaw (F1 0.955 vs 0.934).
  - Implication: a precedent for criterion-level F1 reporting.
  - Source: [arXiv:2611.22841](https://arxiv.org/abs/2611.22841)
- **LiteTrajEval.** "Lightweight, Rubric-Guided Trajectory Evaluation for Production AI Agents", Linh-An Phan et al., 2026; arXiv:2610.03315. Offline rule profiles plus one rubric-guided judge under a fixed token budget. Failure-localization alignment improves by 20-35 points on Magentic-One and up to 23 points on τ-retail over AgentRx, at about 6× lower cost. — [arXiv:2610.03315](https://arxiv.org/abs/2610.03315)
- **GCPC.** "Grounded Checklist Partial Credit for Agent Skill Trajectories", Suliu Qin et al., 2026; arXiv:2608.27487.
  - Method: an LLM instantiates human-written reusable rules into a task checklist, using both the instruction and the official verifier. A judge scores each item only from execution-log evidence and **abstains when evidence is missing**.
  - Result: AUC 0.689 against 0.619 for holistic judging.
  - Source: [arXiv:2608.27487](https://arxiv.org/abs/2608.27487)
- **CM2.** "CM2: Reinforcement Learning with Checklist Rewards for Multi-Turn and Multi-Step Agentic Tool Use", Zhen Zhang et al., 2026; arXiv:2602.12268. Turn-level binary checklist criteria with evidence grounding serve as RL rewards. It improves over SFT by 8 points on a τ-bench variant (the abstract's rendering is garbled; likely τ²-Bench, UNVERIFIED), 10 on BFCL-V4 and 12 on ToolSandbox. — [arXiv:2602.12268](https://arxiv.org/abs/2602.12268)

#### Rubric trees and requirement checklists for long-horizon outputs
- **Mind2Web 2.** "Mind2Web 2: Evaluating Agentic Search with Agent-as-a-Judge", Boyu Gou et al., 2025; NeurIPS 2025 (venue per Semantic Scholar); arXiv:2506.21506.
  - Data: 130 tasks built with more than 1,000 hours of human labor.
  - Judging: tree-structured rubrics with critical, non-critical and sequential nodes, judged by agents.
  - Judge correctness: only 7 of 720 nodes were genuine verifier errors (99.03%). Three discrepancies came from overly strict or lenient verifier judgments.
  - Results: the best system reaches 50-70% of human performance.
  - Sources: [arXiv:2506.21506](https://arxiv.org/abs/2506.21506); [full text](https://arxiv.org/html/2506.21506)
- **Other works covered above:** Agent-as-a-Judge (Section 2), PaperBench and ResearchRubrics (Section 1), DR Tulu (Section 3), and TheAgentCompany, tau-bench, AppWorld, ST-WebAgentBench, OS-Harm and R-Judge (Section 4).

### Inferences
- Precedents exist for each element of the team's design:
  - **Required items:** Mind2Web 2 critical nodes and WebJudge key points.
  - **Prohibited items:** Universal Verifier Step 7 and OS-Harm safety labels.
  - **"Unknown" outcome:** GCPC abstention, VeriCUA unresolved requirements, and Web-Shepherd "In Progress".
- The team's value lies in measuring these choices on AgentRewardBench's expert labels with paired statistics.
- The Universal Verifier's finding that some AgentRewardBench "successes" fail stricter guidelines (8 of 30) suggests that some of the team's "rejected good runs" may be label or guideline disagreements rather than verifier errors. This is worth auditing.

### Gaps
- The Universal Verifier reports no precision or calibration, and many 2026 agent-verifier papers report numbers only in full text that I did not read (VeriCUA, AdaptRubric details).

---

## 6. Calibration, uncertainty, and strictness of rubric-based judges

### Takeaway
Calibrating aggregation over item-level confidences is an active 2026 topic:
- **Learned calibration:** LLM-Rubric, RocketEval.
- **Conformal per-criterion weights:** URW.
- **Judge ensembles weighted by confidence:** RaRE.
- **Item response theory (IRT) calibration across queries:** RCP.

These are all on text or RL tasks. On strictness the evidence is consistent: rubric, keypoint and checklist verifiers for web agents trade lower FPR for higher FNR.

### Cited Findings
- **LLM-Rubric.** Calibrated aggregation of per-question answer distributions halves RMS error against uncalibrated scoring. — [arXiv:2501.00274](https://arxiv.org/abs/2501.00274)
- **RocketEval.** Weak judges' errors stem from "high uncertainty and positional bias", and checklist items are reweighted against annotations. — [arXiv:2503.05142](https://arxiv.org/abs/2503.05142)
- **URW.** "Rubric Judgments Lack Uncertainty: Conformal Weighting for LLM Evaluation", Licheng Pan et al., 2026; arXiv:2610.21214. Verifier confidence varies across criteria, yet existing methods aggregate as if all judgments were equally reliable. URW converts per-criterion uncertainty, taken from paraphrased judgment templates, into split-conformal weights. It improves pairwise preference accuracy and RL alignment; the abstract gives no numbers. — [arXiv:2610.21214](https://arxiv.org/abs/2610.21214)
- **RaRE.** "Judging the Judges: Confidence and Disagreement in Rubrics as Rewards", Michael Tian-Yue Liu et al., 2026; arXiv:2610.21179. The choice of judge alone causes a large spread in RaR outcomes. A soft-Likert reward weighted by judge log-probabilities, plus dropping rollouts where judges disagree, beats every single-judge variant on HealthBench and GPQA-Diamond. Plain averaging does not beat the best single judge. — [arXiv:2610.21179](https://arxiv.org/abs/2610.21179)
- **RCP.** "Rubric-Calibrated Preferences: Cross-Query Calibration of LLM Judgments via Item Response Theory", Fabian David Schmidt et al., 2026; arXiv:2609.35739. Yes/no criteria of increasing stringency act as a shared IRT scale. Correlation with human grades rises from 0.538 to 0.795, and AUC from 0.651 to 0.910 (in retrieval). — [arXiv:2609.35739](https://arxiv.org/abs/2609.35739)
- **ICW.** "Not All Criteria Matter: Importance-Aware Criteria Weighting for Rubric-Based LLM Evaluation", Haocheng Yang et al., 2026; arXiv:2610.19915. Weights derived from pairwise importance comparisons (via a principal eigenvector) beat uniform weighting. — [arXiv:2610.19915](https://arxiv.org/abs/2610.19915)
- **Decision models vs LLM judges.** Decision-model confidence ranks its own errors, but cascades to LLM judges gain at most 2.7 points because their errors are correlated. — [arXiv:2609.29769](https://arxiv.org/abs/2609.29769)
- **Strictness of the Universal Verifier.** The figures below are the paper's own Table 2 outcome metrics, confirmed from the full text; recall is computed as 1 - FNR.

  | Set | UV FPR | UV FNR | Baseline FNR |
  |---|---|---|---|
  | Internal | 0.01 | 0.32 | WebJudge 0.33, WebVoyager 0.24 |
  | Online-Mind2Web | 0.08 | 0.31 | 0.12 for both |

  Upgrading the baselines to GPT-5.2 lowered their FPR but "dramatically increases FNR (0.24→0.44)". — [full text](https://arxiv.org/html/2604.06240)
- **Other strictness evidence.** On AgentRewardBench, WebJudge with o4-mini gets P 82.0 / R 47.8 ([full text](https://arxiv.org/html/2504.01382)). Rule-based evaluation gets P 83.8 / R 55.9 ([full text](https://arxiv.org/html/2504.08942)). OS-Harm's safety judge has precision 95% but recall 64% ([full text](https://arxiv.org/html/2506.14866)). HealthBench's consensus criteria have higher precision but lower recall ([full text](https://arxiv.org/html/2505.08775)).

### Inferences
- Treating "unknown" as fail is a strictness choice. Treating it as abstain turns the checklist into a selective verifier, which can be evaluated with risk-coverage curves.
- Item-level confidence could be aggregated with an LLM-Rubric-style calibrator, URW-style conformal weights, or RaRE-style ensembles. This is a natural, under-explored extension for web-agent verification.

### Gaps
- I found no paper reporting expected calibration error, or another calibration metric, for trajectory-level success probabilities built from item-level checklist confidences on web or computer-use agents.

---

## 7. What a rigorous checklist-vs-holistic comparison on agent trajectories needs to cite and control for

### Takeaway
A credible comparison has to separate the effect of decomposition from the effects of backbone, evidence, aggregation rule, operating point, label quality and judge variance. It should report precision, recall, FPR and FNR (or full curves) per benchmark.

### Cited Findings
- **Same backbone and evidence.** The Universal Verifier shows that backbone upgrades move FPR and FNR in opposite directions, and attributes its own gains to architecture ([full text](https://arxiv.org/html/2604.06240)). WebJudge ablates chain-of-thought, keypoint-wise and combined judging with the backbone held fixed ([full text](https://arxiv.org/html/2504.01382)).
- **Metrics and operating point.** AgentRewardBench uses precision as its primary metric ([full text](https://arxiv.org/html/2504.08942)). GCPC compares with AUC ([arXiv:2608.27487](https://arxiv.org/abs/2608.27487)). The Universal Verifier reports κ, FPR, FNR and F1 ([full text](https://arxiv.org/html/2604.06240)).
- **Aggregation rule.** Compare AND-gating with partial credit and weights:
  - critical versus non-critical nodes (Mind2Web 2, [full text](https://arxiv.org/html/2506.21506));
  - weighted trees (PaperBench, [full text](https://arxiv.org/html/2504.01848));
  - implicit versus explicit aggregation (RaR, [full text](https://arxiv.org/html/2507.17746));
  - learned or calibrated aggregation (LLM-Rubric, [arXiv:2501.00274](https://arxiv.org/abs/2501.00274); RocketEval, [arXiv:2503.05142](https://arxiv.org/abs/2503.05142)).
- **Handling of unknown or conditional items.** Options include abstaining (GCPC, [arXiv:2608.27487](https://arxiv.org/abs/2608.27487)), dropping conditional criteria from the denominator (Universal Verifier, [full text](https://arxiv.org/html/2604.06240)), and an "In Progress" partial score (Web-Shepherd, [full text](https://arxiv.org/html/2505.15277)).
- **Rubric source.** Compare instruction-only with candidate-based generation (RLCF, [full text](https://arxiv.org/html/2507.18624)), and generated with expert rubrics (RubricBench, [arXiv:2603.01562](https://arxiv.org/abs/2603.01562); Coverage Selection Gap, [arXiv:2611.25557](https://arxiv.org/abs/2611.25557)).
- **Label-noise ceiling.** Benchmark against human-human agreement:
  - human outcome κ of 0.53-0.57 in CUAVerifierBench ([full text](https://arxiv.org/html/2604.06240));
  - 10-30% pairwise disagreement between human evaluators in DevAI ([full text](https://arxiv.org/html/2410.10934));
  - physician agreement of 55-75% in HealthBench ([full text](https://arxiv.org/html/2505.08775)).
- **Judge variance.** Use multiple runs or a majority vote (Universal Verifier, [full text](https://arxiv.org/html/2604.06240)) and multiple judges (RaRE, [arXiv:2610.21179](https://arxiv.org/abs/2610.21179)). AgentRewardBench found that "no single LLM excels across all benchmarks" ([arXiv:2504.08942](https://arxiv.org/abs/2504.08942)).
- **Validity tests.** Apply perturbation tests (RubricRobustness, [arXiv:2612.05184](https://arxiv.org/abs/2612.05184)) and counterfactual flips (rubric artifacts, [arXiv:2609.02942](https://arxiv.org/abs/2609.02942)).
- **Side effects as a separate target.** Report side-effect detection precision and recall against AgentRewardBench's side-effect labels, where LLM judges reach only about 7-14% precision ([full text](https://arxiv.org/html/2504.08942)).

### Inferences
Minimum protocol for the team:
1. Same backbone, prompt budget and evidence (screenshots, accessibility tree, actions) for both judges.
2. Paired, task-level comparison with CIs. The repository history suggests this is already done.
3. Per-benchmark P/R/FPR/FNR plus PR curves, or precision at matched recall.
4. Ablations of the aggregation rule (AND versus weighted versus learned) and of the handling of unknown items.
5. A checklist-source ablation: instruction-only versus trajectory-revised.
6. A manual audit of a stratified sample of rejected good runs, classified by cause: phantom or over-specified item, unknown mapped to fail, missing evidence, judge error, or label disagreement.
7. A side-effect evaluation against expert labels.
8. If the generic side-effect item was designed after looking at results, evaluate it on a held-out split.

### Gaps
- No standard protocol for this comparison exists in the literature. The list above is synthesized from practice across papers.

---

## 8. Positioning implications

### Takeaway
The team's central result (stricter but no more precise; misses prohibited items) is largely **already known in spirit**, but **not yet measured this way on AgentRewardBench**. It should be framed as a careful empirical replication and diagnosis of a known trade-off on expert-labelled web trajectories, not as a new verifier.

### Cited Findings (what is already established)
- **Decomposed web verifiers are stricter: lower FPR, higher FNR.** WebJudge keypoint-wise judging is "overly strict", with P 82.0 / R 47.8 on AgentRewardBench ([full text](https://arxiv.org/html/2504.01382)). The Universal Verifier has FPR 0.01-0.08 but FNR 0.31-0.32 ([full text](https://arxiv.org/html/2604.06240)). Rule-based evaluation scores P 83.8 / R 55.9 ([full text](https://arxiv.org/html/2504.08942)).
- **Checklists improve consistency more than accuracy.** See CheckEval ([arXiv:2403.18771](https://arxiv.org/abs/2403.18771)), Agreement Without Alignment ([arXiv:2610.13303](https://arxiv.org/abs/2610.13303)) and Furuhashi et al. ([arXiv:2508.15218](https://arxiv.org/abs/2508.15218)).
- **Instruction-only checklists are incomplete, and criteria cannot be fixed a priori.** See Shankar et al. on criteria drift ([arXiv:2404.12272](https://arxiv.org/abs/2404.12272)), RLCF's direct versus candidate-based comparison ([full text](https://arxiv.org/html/2507.18624)), HealthBench's "not comprehensive" ([full text](https://arxiv.org/html/2505.08775)), OnlineRubrics ([arXiv:2510.07284](https://arxiv.org/abs/2510.07284)) and DR Tulu ([arXiv:2511.19399](https://arxiv.org/abs/2511.19399)).
- **Negative criteria are hard to generate and to judge, and generic universal items are the usual patch.** See RaR on Pitfall criteria ([full text](https://arxiv.org/html/2507.17746)), AgentRewardBench side-effect precision of about 7-14% ([full text](https://arxiv.org/html/2504.08942)), RLCF's universal requirements ([full text](https://arxiv.org/html/2507.18624)) and the Universal Verifier's side-effect step ([full text](https://arxiv.org/html/2604.06240)).
- **The TA's "rubrics" remark** most plausibly refers to signed or weighted rubrics or to separate process and outcome scoring. Examples are HealthBench's negative points ([arXiv:2505.08775](https://arxiv.org/abs/2505.08775)), RaR's Pitfall items ([arXiv:2507.17746](https://arxiv.org/abs/2507.17746)), Mind2Web 2's critical and non-critical nodes ([arXiv:2506.21506](https://arxiv.org/abs/2506.21506)) and the Universal Verifier's process/outcome split with side-effect penalties ([arXiv:2604.06240](https://arxiv.org/abs/2604.06240)). All of these encode the required/prohibited distinction as signed or gated criteria, not as a separate checklist type.

### Inferences

**What would be new, if done carefully**
1. A paired, same-backbone, task-level comparison of an instruction-only checklist judge against a holistic judge over all 1,302 AgentRewardBench trajectories, broken down by benchmark, with full PR or ROC curves. This would show whether the checklist only shifts the operating point or actually dominates.
2. A quantified coverage audit on agent data. Measure what fraction of generated checklists contain any prohibited item, and what fraction of expert-labelled side-effect trajectories are covered by at least one applicable prohibited item. This turns the TA's concern into a number. (No prior measurement found.)
3. A causal breakdown of rejected good runs: phantom or over-specified required items, unknown mapped to fail, missing evidence, judge error, or guideline disagreement. The Universal Verifier found 8 of 30 AgentRewardBench "successes" debatable under stricter guidelines.
4. Using item-level fail or unknown as an uncertainty signal for selective verification (abstain or escalate) with risk-coverage curves. Existing uncertainty-aware rubric aggregation (LLM-Rubric, URW, RaRE, RCP) is for text or RL, and I found no application to web-trajectory verification.
5. Ablations of instruction-only versus trajectory-revised (a posteriori) checklists, and of AND versus soft or learned aggregation.

**Weak claims to avoid**
- "The checklist verifier is better or more accurate." Precision did not improve, and the rise in rejections matches the known strictness trade-off.
- "Checklists capture side effects." Most lacked prohibited items, the generic item was added post hoc, and LLM side-effect judging has very low precision on AgentRewardBench.
- "Requirements and prohibitions can be enumerated from the instruction." This is contradicted by criteria drift, HealthBench's admission, and RLCF's direct versus candidate-based gap.
- "A new verifier design." Checklist, key-point and rubric verifiers for web and computer-use agents already exist: Web-Shepherd, WebJudge, Mind2Web 2, the Universal Verifier, AdaptRubric, VeriCUA and Gandalf.
- "Lower false success means a more robust verifier." This needs matched-recall or curve-based evidence.
- Generalization beyond one backbone or benchmark. Judge choice alone shifts outcomes (RaRE), and no AgentRewardBench judge excels on every benchmark.

**Suggested framing sentence**

> "Consistent with prior findings that decomposed and keypoint-based verifiers are stricter (Xue et al., 2025; Rosset et al., 2026) and that instruction-only checklists are incomplete (Shankar et al., 2024; Viswanathan et al., 2025; Gunjal et al., 2025), we quantify on AgentRewardBench's expert labels how an a-priori checklist verifier trades false successes for false rejections, diagnose the causes of those rejections, and measure how rarely instruction-derived checklists anticipate side effects."

### Gaps

**Search limits**
- The search covered arXiv, Semantic Scholar metadata and web search up to 2026-12-11.
- arXiv and Semantic Scholar rate limits (HTTP 429) blocked bulk abstract retrieval late in the session.
- An unpublished or very recent head-to-head study on AgentRewardBench may exist and was not found.

**2026 papers whose title, first author, ID and date were confirmed from an arXiv API listing, but whose content I did not read.** Cite them only as further reading or after reading them:
- "Eat Your Precision: Precision Objective Mitigates Reward Hacking in Rubric-based RL" (Hyun Ryu, arXiv:2610.33512)
- "Scoring Higher, Answering Worse: Mitigating Reward Hacking in Rubric-Based RL via Protocol-Level Rubrics" (Maoqi Liu, arXiv:2609.38847)
- "RARE: Reinforcement Learning with Adaptive Rubric Evolution for Open-Ended Generation" (Xueyun Tian, arXiv:2610.25434)
- "Breaking the Rubric Ceiling: BiLevel Solution-Rubric Co-Evolution for Non-Verifiable Tasks" (Jingcheng Liang, arXiv:2612.05418)
- "Revisiting the Necessity of Serial Rubric Evaluation for Generative Video Reward Models" (Yuan-Ming Li, arXiv:2612.12565)
- "DRACO: Fine-Grained Credit Assignment with Dynamic Rubrics for Long-Horizon Agent Training" (Shubham Gandhi, arXiv:2609.04094)
- "Repository-Grounded Rubrics for Execution-Free Evaluation of Coding Agents" (Matej Gerek, arXiv:2611.23309)
- "When the Critic Falls Behind: Co-Evolving Rubrics and Harnesses for Continual Agent Self-Improvement" (Hao Chen, arXiv:2610.36826)
- "Rubrics Carry the Standard: Shapley Attribution for Checklist-Based LLM Judges" (Saeid Asgari, arXiv:2610.24971)
- "Best-of-N Selection with Discrete Judges: Exact Analysis and Rubric Design" (Samir Abdaljalil, arXiv:2612.10757)
- "P-Check: Advancing Personalized Reward Model via Learning to Generate Dynamic Checklist" (Kwangwook Seo, arXiv:2601.02986, ACL 2026 Main per arXiv comment)
- "DR Tulu 2: Scaling Simulated Environments for Deep Research Agents" (Zijian Chen, arXiv:2612.02821)

**Numbers to re-check before publication.** These came from fetched full-text HTML through a summarizing tool and should be checked against the PDFs before they go into tables:
- the Universal Verifier's Table 2;
- the AgentRewardBench precision and recall figures;
- WebJudge's Table 4 and Table B.5;
- ST-WebAgentBench's task count, which conflicts between versions.
