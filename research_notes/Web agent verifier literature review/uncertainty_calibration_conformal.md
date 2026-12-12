# Uncertainty quantification, calibration, selective prediction, deferral and conformal/risk-control guarantees for LLM verifiers, LLM judges and LLM agents (state of the art as of 11 Dec 2026)

Verification legend (applies to every entry below):
- **ID verified**: the arXiv ID, exact title, first author, and first-posting date were checked in this session against the arXiv API (export.arxiv.org) or the arXiv abstract page. Semantic Scholar metadata was used as a second check for the key papers.
- **Venue**: the venue comes from (a) the authors' own arXiv comment line, (b) Semantic Scholar venue metadata, or (c) a proceedings or publisher page found in search. Each entry names which one. Where none of these confirmed a venue, the entry says **venue UNVERIFIED**; cite the arXiv ID only.
- Numbers are quoted only from abstracts or full-text pages read in this session. Method descriptions of classic papers whose abstracts were not re-read here are kept generic, and their numbers are omitted.

---

## Q1. Foundations of LLM confidence estimation and calibration: which confidence signals work?

### Takeaway
Four families of black-box signals have strong evidence behind them:
- Sampling agreement (self-consistency and semantic entropy) is usually the strongest training-free signal.
- Token-probability self-evaluation (P(True)) needs logit access.
- Verbalized confidence is cheap and sometimes well calibrated for RLHF models, but it is systematically overconfident and highly prompt-sensitive.
- Trained or recalibrated estimators are covered in Q2.

No raw signal should be used without (i) measuring its calibration (ECE/Brier) and discrimination (AUROC) against labels, and (ii) recalibrating it on held-out data. This applies to the team's heuristic 0.9·min + 0.1·mean of verbalized confidences.

### Cited Findings
- **"On Calibration of Modern Neural Networks"**, Guo et al., 2017, ICML 2017 (arXiv comment), arXiv:1706.04599 (ID verified).
  - Method: the canonical study showing that modern deep classifiers are miscalibrated. It popularized reliability diagrams and expected calibration error (ECE), and showed that one-parameter temperature scaling fit on a held-out set is a strong post-hoc fix.
  - Implication: this is the standard citation for "calibration has been studied". Any confidence the verifier emits should be recalibrated on held-out tasks (temperature, Platt or isotonic) before thresholds are chosen. — [arXiv](https://arxiv.org/abs/1706.04599)
- **"Language Models (Mostly) Know What They Know"**, Kadavath et al., 2022, arXiv preprint (Anthropic; no venue), arXiv:2207.05221 (ID verified).
  - Method: larger models are well calibrated on multiple-choice and true/false questions "when they are provided in the right format". This motivates P(True): the model proposes an answer, then is asked for the probability that the answer is correct.
  - Findings: self-evaluation improves when the model sees many of its own samples first. A separately trained P(IK) ("I know") head partially generalizes but "struggle[s] with calibration of P(IK) on new tasks".
  - Implication: a judge's P(True) of its own verdict is a principled signal, but it needs logprobs and degrades out of distribution. — [arXiv](https://arxiv.org/abs/2207.05221)
- **"Teaching Models to Express Their Uncertainty in Words"**, Lin et al., 2022, TMLR 2022 (Semantic Scholar), arXiv:2205.14334 (ID verified).
  - Method: GPT-3 was fine-tuned to output "verbalized probability" (e.g., "90% confidence") on the CalibratedMath suite.
  - Findings: these words map to well-calibrated probabilities and stay moderately calibrated under distribution shift.
  - Implication: well-calibrated verbalized confidence came from fine-tuning, not zero-shot prompting. The team's zero-shot verbalized confidences inherit none of this guarantee. — [arXiv](https://arxiv.org/abs/2205.14334)
- **"Just Ask for Calibration: Strategies for Eliciting Calibrated Confidence Scores from Language Models Fine-Tuned with Human Feedback"**, Tian et al., 2023, EMNLP 2023 (arXiv comment), arXiv:2305.14975 (ID verified).
  - Finding: for RLHF models (ChatGPT, GPT-4, Claude), verbalized confidences are "typically better-calibrated than the model's conditional probabilities" on TriviaQA, SciQ and TruthfulQA, "often reducing the expected calibration error by a relative 50%".
  - Implication: verbalized confidence is a legitimate baseline, but these were short-answer QA tasks, not long agent trajectories. — [arXiv](https://arxiv.org/abs/2305.14975)
- **"Can LLMs Express Their Uncertainty? An Empirical Evaluation of Confidence Elicitation in LLMs"**, Xiong et al., 2024, ICLR 2024 (arXiv comment), arXiv:2306.13063 (ID verified).
  - Method: a framework of three components: prompting for verbalized confidence, sampling multiple responses, and aggregating consistency. It is evaluated on calibration and failure prediction across five LLMs.
  - Findings: (1) "LLMs, when verbalizing their confidence, tend to be overconfident". (2) Calibration and failure prediction improve with scale. (3) Consistency across samples plus better aggregation mitigates overconfidence. (4) The white-box vs black-box gap is narrow ("0.522 to 0.605 in AUROC").
  - Implication: this is the key citation for "verbalized confidence is overconfident; add sampling consistency". — [arXiv](https://arxiv.org/abs/2306.13063)
- **"Self-Consistency Improves Chain of Thought Reasoning in Language Models"**, Wang et al., 2023, ICLR 2023 (arXiv comment), arXiv:2203.11171 (ID verified).
  - Method: sample several reasoning paths and take the majority answer. The agreement fraction among samples is a free confidence signal, used as such by Xiong et al. 2024 and as the "black-box consistency" family in agent UQ.
  - Implication: run the judge k times per trajectory and use the verdict-agreement rate as a confidence score. — [arXiv](https://arxiv.org/abs/2203.11171)
- **"SelfCheckGPT: Zero-Resource Black-Box Hallucination Detection for Generative Large Language Models"**, Manakul et al., 2023, EMNLP 2023 (arXiv comment), arXiv:2303.08896 (ID verified).
  - Method: detects hallucinated content by checking whether a response's claims are consistent with other sampled responses. It needs no external knowledge base and no logits.
  - Implication: the same "consistency across samples" logic applies to judge rationales about a trajectory. — [arXiv](https://arxiv.org/abs/2303.08896)
- **"Semantic Uncertainty: Linguistic Invariances for Uncertainty Estimation in Natural Language Generation"**, Kuhn et al., 2023, ICLR 2023 Spotlight (arXiv comment), arXiv:2302.09664 (ID verified).
  - Method: introduces semantic entropy, which clusters sampled generations by meaning (bidirectional entailment) and computes entropy over meaning clusters rather than token sequences.
  - Implication: for a judge with a discrete verdict (accept/reject), semantic entropy reduces to the entropy of the verdict distribution across samples. — [arXiv](https://arxiv.org/abs/2302.09664)
- **"Detecting hallucinations in large language models using semantic entropy"**, Farquhar et al., 2024, *Nature* 630:625–630, DOI 10.1038/s41586-024-07421-0 (verified via Semantic Scholar DOI lookup; not on arXiv).
  - Finding: entropy-based estimators computed "at the level of meaning rather than specific sequences of words" detect confabulations. The method "works across datasets and tasks without a priori knowledge of the task, requires no task-specific data".
  - Implication: this is the high-profile citation for sampling-based uncertainty. — [DOI](https://doi.org/10.1038/s41586-024-07421-0)
- **"Calibration of Pre-trained Transformers"**, Desai et al., 2020, EMNLP 2020 (arXiv comment), arXiv:2003.07892 (ID verified).
  - Method: an early NLP calibration study of BERT/RoBERTa showing that temperature scaling is an effective post-hoc fix in-domain.
  - Implication: supports reporting ECE before and after temperature scaling. — [arXiv](https://arxiv.org/abs/2003.07892)
- **"A Survey of Confidence Estimation and Calibration in Large Language Models"**, Geng et al., 2023/2024, arXiv:2311.08298 (ID verified; the NAACL 2024 venue is **UNVERIFIED** in this session).
  - Content: a survey of white-box (logit, internal-state) and black-box (verbalized, consistency) confidence methods and calibration techniques for LLMs. — [arXiv](https://arxiv.org/abs/2311.08298)
- **"A Survey on Uncertainty Quantification of Large Language Models: Taxonomy, Open Research Challenges, and Future Directions"**, Shorinwa et al., 2024, arXiv:2412.05563 (ID verified; venue **UNVERIFIED**).
  - Content: a taxonomy of token-level, self-verbalized, semantic-similarity and mechanistic-interpretability UQ methods. — [arXiv](https://arxiv.org/abs/2412.05563)
- **"From Passive Metric to Active Signal: The Evolving Role of Uncertainty Quantification in Large Language Models"**, Zhang et al., 2026, ACL 2026 (arXiv comment), arXiv:2601.15690 (ID verified).
  - Content: a 2026 survey arguing that uncertainty is shifting from a "passive diagnostic metric to an active control signal" in reasoning, in autonomous agents ("metacognitive decisions about tool use and information seeking") and in RL.
  - Implication: a current survey citation for the 2026 framing. — [arXiv](https://arxiv.org/abs/2601.15690)
- **Critiques of verbalized confidence: overconfidence**
  - **"Overconfidence is Key: Verbalized Uncertainty Evaluation in Large Language and Vision-Language Models"**, Groot et al., 2024, TrustNLP workshop @ NAACL 2024 (arXiv comment), arXiv:2405.02917 (ID verified). It evaluates verbalized uncertainty in LLMs and VLMs and, as the title states, finds pervasive overconfidence. — [arXiv](https://arxiv.org/abs/2405.02917)
  - **"Relying on the Unreliable: The Impact of Language Models' Reluctance to Express Uncertainty"**, Zhou et al., 2024, ACL 2024 (arXiv comment), arXiv:2401.06730 (ID verified). It studies how LMs rarely express uncertainty and how users over-rely on confident-sounding outputs. — [arXiv](https://arxiv.org/abs/2401.06730)
  - **"What Large Language Models Know and What People Think They Know"**, Steyvers et al., 2025, *Nature Machine Intelligence* (arXiv journal_ref; DOI 10.1038/s42256-024-00976-7), arXiv:2401.13835 (ID verified). It studies the gap between a model's internal confidence and the confidence humans infer from its explanations. — [arXiv](https://arxiv.org/abs/2401.13835)
  - **"On Verbalized Confidence Scores for LLMs"**, Yang et al., 2024 (v2 2026), arXiv:2412.14737 (ID verified; venue **UNVERIFIED**). Finding: "the reliability of these scores strongly depends on how the model is asked", though well-calibrated scores can be extracted with certain prompt methods. — [arXiv](https://arxiv.org/abs/2412.14737)
  - **"Towards Uncertainty-Aware Language Agent"**, Han et al., 2024, Findings of ACL 2024 (arXiv comment), arXiv:2401.14016 (ID verified). Its analyses "underscore the unreliability of verbalised confidence of LLMs as a proxy for uncertainty". — [arXiv](https://arxiv.org/abs/2401.14016)
  - **"Agentic Uncertainty Reveals Agentic Overconfidence"**, Kaddour et al., 2026, arXiv preprint, arXiv:2602.06948 (ID verified). Agents asked for success probabilities before, during and after execution are overconfident: "some agents that succeed only 22% of the time predict 77% success". — [arXiv](https://arxiv.org/abs/2602.06948)
  - In the judge setting, verbalized confidence had the worst discrimination of all signals tested in Trust or Escalate (GPT-4-turbo on AlpacaEval: AUROC 0.550 vs 0.723 for Simulated Annotators; see Q4). — [arXiv HTML](https://arxiv.org/html/2407.18370v1)

### Inferences
- The team's result that almost all unsure items carried confident-looking verbalized labels is the textbook overconfidence failure documented by Xiong 2024, Groot 2024, Han 2024 and Kaddour 2026. It should be framed as an expected finding with these citations, not as an anomaly.
- 0.9·min + 0.1·mean is an untested aggregation rule. The literature's default is to treat it as one candidate score, measure its ECE, Brier and AUROC, and compare it against sample agreement and P(True).

### Gaps
- No paper found in this session measures verbalized-confidence calibration specifically for LLM judges of web-agent trajectories. The closest are Kaddour 2026 (agent self-assessment), Bouchard 2026 and AgentRewardBench (judge accuracy only); see Q7.
- Numerical results of Guo 2017, Wang 2023 and SelfCheckGPT were not re-read here and are intentionally omitted.

---

## Q2. Can an auxiliary or external model estimate another model's correctness? (Answer to the "rando model" objection)

### Takeaway
Yes, and the best 2024–2026 evidence says this works at least as well as self-assessment.
- Correctness predictors trained on a few hundred to a few thousand labeled outcomes of the target system reach AUROC of about 0.85–0.93, with ECE of about 0.02–0.03, on QA and SQL tasks.
- A model predicting its *own* correctness "generally performs no better than an unrelated LLM" (GCM, ICML 2026).
- The objection is right about one thing: an *untrained, uncalibrated* external judge's raw confidence is unreliable. The fix is to train or calibrate the estimator on the target's labeled history, then validate it on held-out tasks.
- Dorner et al. (ICLR 2025) add a sharp limit for evaluation: a judge no more accurate than the evaluated system can at most halve the number of human labels needed.

### Cited Findings
- **"Generalized Correctness Models: Learning Calibrated and Model-Agnostic Correctness Predictors from Historical Patterns"**, Xiao et al., 2025, ICML 2026 (arXiv comment), arXiv:2509.24988 (ID verified).
  - Finding: "an LLM attempting to predict the correctness of its own outputs generally performs no better than an unrelated LLM". On MMLU, Llama3-70B predicting its own correctness reaches 77.6% vs 78.2% for Qwen2.5-72B predicting it (Intro/Fig. 1). The authors conclude models have "little to no privileged information about their own correctness".
  - Method: GCMs are trained on correctness histories of many LLMs.
  - Numbers:
    - Llama3.1-8B on MMLU: .820 accuracy / .023 ECE / .890 AUROC, vs P(True) .741 / .219 / .807 (Table 2).
    - Vs Llama3-70B P(True): .849 AUROC vs .584 (Table 4).
    - Spider (SQL): AUROC .891–.929 (Table 3).
    - Post-hoc calibration with 5% target data cut GCM ECE on TriviaQA from .105 to .031 (Table 8).
  - Implication: this is the direct rebuttal to "a rando model can't estimate uncertainty for the model under test". What matters is training on the target's labeled history, not being the same model. — [arXiv](https://arxiv.org/abs/2509.24988); numbers from [arXiv HTML v2](https://arxiv.org/html/2509.24988v2)
- **"Large Language Models Must Be Taught to Know What They Don't Know"**, Kapoor et al., 2024, NeurIPS 2024 (arXiv comment), arXiv:2406.08391 (ID verified).
  - Claims: "prompting on its own is insufficient to achieve good calibration". Fine-tuning (LoRA) on "a thousand graded examples [is] sufficient to outperform baseline methods". "Many models can be used as general-purpose uncertainty estimators, applicable not just to their own uncertainties but also the uncertainty of other models".
  - Numbers:
    - Out-of-distribution coding (LiveCodeBench), Mistral-7B: LoRA+Prompt AUROC 85.1% / ECE 21.4% vs zero-shot classifier AUROC 66.2% / ECE 70.2% (Table 3).
    - KL-regularized training, mean over 6 models: ECE 10.8%, AUROC 71.6% (Table 1).
    - Mistral-7B estimates LLaMA-2-7B's correctness with higher AUROC than LLaMA-2-7B itself (Fig. 5; exact values only in the figure).
  - Implication: with ~116 labeled calibration tasks the team cannot fine-tune, but a logistic-regression calibrator on judge features is the lightweight analogue. — [arXiv](https://arxiv.org/abs/2406.08391); numbers from [arXiv HTML v3](https://arxiv.org/html/2406.08391v3)
- **"Calibrating Large Language Models Using Their Generations Only"** (APRICOT), Ulmer et al., 2024, ACL 2024 (Semantic Scholar; pp. 15440–15459), arXiv:2403.05973 (ID verified).
  - Method: trains an auxiliary model to predict an LLM's confidence from its input and output text alone. It "does not require access to the target model beyond its output".
  - Finding: competitive calibration error for white-box and black-box LLMs on closed-book QA. (Exact numbers were not read in this session.)
  - Implication: this is the canonical external-calibrator citation for black-box judges. — [arXiv](https://arxiv.org/abs/2403.05973)
- **"Predicting the Performance of Black-box LLMs through Follow-up Queries"**, Sam et al., 2025, NeurIPS 2025 (arXiv comment), arXiv:2501.01558 (ID verified; Semantic Scholar lists the camera-ready title variant "...Black-box Language Models with Follow-up Queries").
  - Method: asks follow-up questions and trains a linear model on the response probabilities.
  - Finding: this "reliably and accurately predicts model correctness" and can "even outperform white-box linear predictors" over activations.
  - Implication: a cheap black-box meta-model recipe for API-only judges. — [arXiv](https://arxiv.org/abs/2501.01558)
- **"Semantic Entropy Probes: Robust and Cheap Hallucination Detection in LLMs"**, Kossen et al., 2024, arXiv preprint (Semantic Scholar lists arXiv only), arXiv:2406.15927 (ID verified).
  - Method: linear probes on the hidden states of a single generation approximate semantic entropy. This removes SE's "5-to-10-fold increase in computation cost".
  - Finding: SEPs "generalize better to out-of-distribution data than previous probing methods that directly predict model accuracy".
  - Implication: an option only for open-weight judges. — [arXiv](https://arxiv.org/abs/2406.15927)
- **"Calibrating LLM Judges: Linear Probes for Fast and Reliable Uncertainty Estimation"**, Radharapu et al., 2025, arXiv preprint (Dec 2025), arXiv:2512.22245 (ID verified).
  - Method: Brier-loss linear probes on reasoning judges' hidden states.
  - Findings: "superior calibration compared to existing methods with ≈10x computational savings". The probes "produce conservative estimates that underperform on easier datasets".
  - Implication: this is judge-specific evidence that a cheap learned estimator beats verbalized confidence. — [arXiv](https://arxiv.org/abs/2512.22245)
- **"Distinguishing the Knowable from the Unknowable with Language Models"**, Ahdritz et al., 2024, ICML 2024 (Semantic Scholar), arXiv:2402.03563 (ID verified).
  - Finding: small linear probes on a small model's embeddings "accurately predict when larger models will be more confident at the token level", and they generalize across text domains.
  - Implication: one model's representations carry usable information about another model's uncertainty. — [arXiv](https://arxiv.org/abs/2402.03563)
- **"The Internal State of an LLM Knows When It's Lying"**, Azaria et al., 2023, arXiv:2304.13734 (ID verified; venue **UNVERIFIED**).
  - Method: a classifier on hidden activations predicts whether statements are true.
  - Implication: an early "meta-model on internals" citation. — [arXiv](https://arxiv.org/abs/2304.13734)
- **"Quantifying Uncertainty in Answers from any Language Model and Enhancing their Trustworthiness"** (BSDetector), Chen et al., 2023, arXiv:2308.16175 (ID verified; venue **UNVERIFIED**).
  - Method: a black-box confidence score combining sampling consistency with the model's self-reflection, applicable to any API LLM.
  - Implication: a black-box combination recipe close to what the team needs. — [arXiv](https://arxiv.org/abs/2308.16175)
- **"Thermometer: Towards Universal Calibration for Large Language Models"**, Shen et al., 2024, ICML 2024 (arXiv comment), arXiv:2403.08819 (ID verified).
  - Method: learns an auxiliary model that outputs a temperature to calibrate an LLM across tasks.
  - Implication: another "external model calibrates the target" citation. — [arXiv](https://arxiv.org/abs/2403.08819)
- **"Do Large Language Models Know What They Don't Know?"**, Yin et al., 2023, Findings of ACL 2023 (arXiv comment), arXiv:2305.18153 (ID verified).
  - Content: an early study of LLM self-knowledge on unanswerable questions. Useful as background for the self-knowledge debate that GCM revisits. — [arXiv](https://arxiv.org/abs/2305.18153)
- **"Limits to scalable evaluation at the frontier: LLM as Judge won't beat twice the data"**, Dorner et al., 2024, ICLR 2025 (arXiv comment), arXiv:2410.13341 (ID verified).
  - Finding: "when the judge is no more accurate than the evaluated model, no debiasing method can decrease the required amount of ground truth labels by more than half". Savings in practice are "even more modest".
  - Implication: this is the defensible version of the TA's skepticism. Judge-based evaluation needs human labels, and the verifier's claimed accuracy must be estimated against them. — [arXiv](https://arxiv.org/abs/2410.13341)

### Inferences
- The strongest rebuttal combines GCM (no privileged self-knowledge, and external correctness models trained on history work) with Kapoor (about 1k labels suffice; cross-model estimation works). The concession is Dorner: a judge's correctness must itself be measured against human labels.
- For a 3-day study, the practical version is a small calibrator (logistic regression) fit on the calibration tasks. Its inputs are judge-derived features: verdict agreement across samples, mean and min verbalized confidence, P(True) if available, and trajectory length. Evaluate it on held-out tasks with cross-fitting.

### Gaps
- The correctness-prediction results are mostly on QA, math and SQL, not on judging multi-step web-agent trajectories. No paper found in this session reports AUROC for an external correctness model on WebArena-style trajectory verdicts. AgentRewardBench reports judge precision and recall, not calibration.
- APRICOT's numeric results were not read in this session.

---

## Q3. Epistemic vs aleatoric for LLMs and agents: is the split well defined, and can LLMs self-report it?

### Takeaway
The split is contested even in classical ML and becomes "blurry and ultimately subjective" for interactive LLM agents (Kirchhof et al., ICML 2025). Estimators meant to separate the two are empirically entangled: rank correlations of 0.8–0.999 between aleatoric and epistemic estimators, cited by Kirchhof from Mucsányi et al., NeurIPS 2024. LLMs are also poor at recognizing ambiguity: GPT-4's disambiguations were correct only 32% of the time (Liu et al., EMNLP 2023). No paper found shows LLMs accurately self-labeling their uncertainty type.

The team's observation that 380 of 381 unsure items were labeled "epistemic" is therefore expected. Asking the judge to name its uncertainty type is not a validated measurement. Principled LLM decompositions exist (input-clarification ensembling; iterative-prompting mutual information), but they are computed from model behavior, not self-reports.

### Cited Findings
- **"Aleatoric and Epistemic Uncertainty in Machine Learning: An Introduction to Concepts and Methods"**, Hüllermeier et al., 2021, *Machine Learning* (Springer) 2021, DOI 10.1007/s10994-021-05946-3, arXiv:1910.09457 (ID and DOI verified).
  - Content: the standard reference defining aleatoric uncertainty (irreducible, data-inherent) vs epistemic uncertainty (reducible, lack of knowledge) and surveying methods.
  - Implication: cite it for definitions, but pair it with Kirchhof 2025 for the critique. — [arXiv](https://arxiv.org/abs/1910.09457)
- **"Position: Uncertainty Quantification Needs Reassessment for Large-language Model Agents"**, Kirchhof et al., 2025, ICML 2025 (arXiv comment "Accepted at ICML 2025"), arXiv:2505.22655 (ID verified).
  - Argument: lists conflicting definitions of epistemic uncertainty (number of plausible models, disagreement, density, "leftover") and of aleatoric uncertainty (Bayes-optimal risk, pointwise ground-truth variance, practitioner labels). These give contradictory answers even on toy examples. For agents, "it becomes blurry and ultimately subjective which uncertainties are reducible", because asking follow-up questions "transforms" aleatoric into epistemic uncertainty.
  - Proposals: three directions:
    - *underspecification uncertainties*, from missing task or context information;
    - *interactive learning*, i.e., asking clarifying questions;
    - *output uncertainties*, which communicate leftover uncertainty in language.
  - The paper cites a benchmarked model that detected ambiguous questions at 57% accuracy, where chance is 50%.
  - Implication: this directly answers the TA's "what are the three uncertainty types?". The team's taxonomy maps loosely onto Kirchhof's "underspecification" (ambiguous instruction) vs missing evidence, but the literature recommends not relying on the aleatoric/epistemic labels. — [arXiv](https://arxiv.org/abs/2505.22655); details from [arXiv HTML](https://arxiv.org/html/2505.22655v1)
- **"Benchmarking Uncertainty Disentanglement: Specialized Uncertainties for Specialized Tasks"**, Mucsányi et al., 2024, NeurIPS 2024 (Semantic Scholar), arXiv:2402.19460 (ID verified).
  - Finding: "no existing approach provides pairs of disentangled uncertainty estimators in practice" (ImageNet benchmark).
  - Implication: even with model internals, separating the two types is unsolved; a single prompt cannot be expected to do it. — [arXiv](https://arxiv.org/abs/2402.19460)
- **"To Believe or Not to Believe Your LLM"**, Abbasi-Yadkori et al., 2024, NeurIPS 2024 per Semantic Scholar venue metadata (not confirmed on a proceedings page), arXiv:2406.02543 (ID verified).
  - Method: an information-theoretic metric, computed through iterative prompting on the model's own previous responses, that "reliably detect[s] when only epistemic uncertainty is large". This makes it possible to detect hallucinations even in multi-answer settings where likelihood thresholds fail.
  - Implication: a principled, behavior-based epistemic signal, as opposed to asking the model to name its uncertainty type. — [arXiv](https://arxiv.org/abs/2406.02543)
- **"Decomposing Uncertainty for Large Language Models through Input Clarification Ensembling"**, Hou et al., 2024, ICML 2024 (arXiv comment), arXiv:2311.08718 (ID verified).
  - Method: generate clarifications of the input, run the LLM on each, and ensemble the results. Disagreement across clarifications gives the aleatoric part ("ambiguity or under-specification") and the remainder the epistemic part.
  - Implication: this is the operational way to measure "ambiguous instruction" uncertainty for a task description. — [arXiv](https://arxiv.org/abs/2311.08718)
- **"We're Afraid Language Models Aren't Modeling Ambiguity"**, Liu et al., 2023, EMNLP 2023 (arXiv comment), arXiv:2304.14399 (ID verified).
  - Finding: on the AmbiEnt benchmark (1,645 examples), GPT-4's disambiguations were "considered correct only 32% of the time in human evaluation, compared to 90%" for the dataset's own disambiguations.
  - Implication: an LLM judge is unlikely to flag "ambiguous instruction" reliably, which explains the near-zero "aleatoric" labels. — [arXiv](https://arxiv.org/abs/2304.14399)
- **"Self-reflective Uncertainties: Do LLMs Know Their Internal Answer Distribution?"**, Kirchhof et al., 2025, arXiv:2505.20295 (title, first author and ID verified via Semantic Scholar title match; abstract not read, so details are **UNVERIFIED**).
  - Content: asks whether LLMs can verbally describe the distribution of their own possible answers.
  - Implication: directly relevant to whether self-reports reflect internal uncertainty. Check the abstract before citing any finding. — [arXiv](https://arxiv.org/abs/2505.20295)
- **"Verbalizing LLM's Higher-order Uncertainty via Imprecise Probabilities"**, Yang et al., 2026, arXiv:2603.10396 (ID verified; venue UNVERIFIED).
  - Finding: classical elicitation leads to "systematic failure modes, particularly in settings that involve ambiguous question-answering".
  - Method: proposes prompt-based elicitation of first- and second-order uncertainty (imprecise probabilities).
  - Implication: a 2026 citation that ambiguity needs a different representation than a single confidence number. — [arXiv](https://arxiv.org/abs/2603.10396)
- **"Distinguishing the Knowable from the Unknowable with Language Models"**, Ahdritz et al., 2024 (see Q2).
  - Content: the paper frames epistemic vs aleatoric using a larger model as proxy ground truth, and finds internal representations of "different types of uncertainty". — [arXiv](https://arxiv.org/abs/2402.03563)
- **"WebUncertainty: Dual-Level Uncertainty Driven Planning and Reasoning For Autonomous Web Agent"**, Zhang et al., 2026, arXiv:2604.17821 (ID verified; venue UNVERIFIED).
  - Method: a web-agent framework with a "Confidence-induced Action Uncertainty (ConActU) strategy to quantify both aleatoric uncertainty (AU) and epistemic uncertainty (EU)" inside MCTS. Evaluated on WebArena and WebVoyager.
  - Implication: shows AU/EU decomposition used as an internal control signal for web agents, computed from sampled action confidences rather than self-labeled. — [arXiv](https://arxiv.org/abs/2604.17821)
- **"Introspective Planning: Aligning Robots' Uncertainty with Inherent Task Ambiguity"**, Liang et al., 2024, NeurIPS 2024 (arXiv comment; Semantic Scholar), arXiv:2402.06529 (ID verified).
  - Method: aligns the planner's uncertainty with the instruction's inherent ambiguity, then uses conformal prediction to request clarification only when needed (see Q7). — [arXiv](https://arxiv.org/abs/2402.06529)

### Inferences
- For the report, a defensible answer to "what were the three types?" is as follows. The team operationalized Kirchhof's *underspecification* ("ambiguous instruction"), *missing evidence* (in a trajectory verifier this is really observability: the trajectory does not show the final state), and *out-of-scope*. The judge's self-labels were not validated, and the literature (Liu 2023; Kirchhof 2025; Mucsányi 2024) predicts that such labels collapse.
- A better design replaces self-labels with measurable proxies:
  - (a) *Missing evidence*: rule-checkable (e.g., no final screenshot or DOM state, or the judge's rationale cites no observation).
  - (b) *Ambiguous instruction*: disagreement across clarified task rewrites, following Hou 2024.
  - (c) *Out of scope*: a task-category rule.
- Validate any of these against roughly 50 human-annotated items with Cohen's κ. Otherwise, drop the taxonomy and report it as a negative result.

### Gaps
- No peer-reviewed work found in this session evaluates LLMs self-classifying their own uncertainty *type* against ground truth. The search summary explicitly found "no paper that cleanly shows LLMs reporting aleatoric and epistemic uncertainty separately and accurately".
- The abstract of Kirchhof et al. 2505.20295 was not read.

---

## Q4. Uncertainty for LLM-as-a-judge specifically (including prediction-powered inference)

### Takeaway
The reference design is **Trust or Escalate** (Jung et al., ICLR 2025):
1. Estimate judge confidence with *Simulated Annotators*, an ensemble over few-shot "annotator personas".
2. Calibrate a threshold with exact binomial upper confidence bounds plus fixed-sequence testing, so that P(judge agrees with humans | judge does not abstain) ≥ 1−α with probability ≥ 1−δ.
3. Cascade cheap judges to stronger ones, splitting δ across judges.

2026 follow-ups (SCOPE and Margin-Adaptive Confidence Ranking at ICML 2026; Judge, Retrieve, or Abstain at COLM 2026) keep this LTT-style recipe and improve the confidence signal. Separately, prediction-powered inference (PPI and its successors) is the correct way to turn many cheap judge verdicts plus a few human labels into a valid estimate of a success rate. Dorner et al. bound its savings at 2× when the judge is no better than the evaluated system.

### Cited Findings
- **"Trust or Escalate: LLM Judges with Provable Guarantees for Human Agreement"**, Jung et al., 2024 (arXiv) / ICLR 2025 (Semantic Scholar lists venue ICLR), arXiv:2407.18370 (ID verified). Details below are from the arXiv v1 full text; the ICLR camera-ready may differ slightly.
  - *Guarantee:* P(f_LM(x) = y_human | c_LM(x) ≥ λ) ≥ 1 − α, holding with probability ≥ 1 − δ over the calibration set (Theorem 1).
  - *Calibration:* R̂(λ) is the disagreement rate among the n(λ) calibration items with confidence ≥ λ. It uses the exact binomial (Clopper-Pearson-type) upper bound R̂⁺(λ) = sup{R : P(Bin(n(λ), R) ≤ ⌈n(λ)R̂(λ)⌉) ≥ δ}.
  - *Threshold scan:* fixed-sequence testing (Bauer 1991), scanning λ downward from 0.999 and choosing λ̂ = inf{λ : R̂⁺(λ′) ≤ α for all λ′ ≥ λ}. The framing follows Bates et al. 2021 (RCPS) and Angelopoulos et al. (LTT), and is compared to Geifman & El-Yaniv's selection with guaranteed risk. It relies on risk being "near-monotonic" in λ.
  - *Simulated Annotators:* N simulated annotators, each given K few-shot human preference annotations. Confidence is c(x) = max_y (1/N) Σ_j p_LM(y | x; annotator j's K examples). K = N = 5 for TL;DR and ChatArena; K = N = 3 for Auto-J.
  - *Cascade:* Mistral-7B-instruct → GPT-3.5-turbo → GPT-4-turbo. Each judge is calibrated on the items the previous judges abstained on, at level δ/|M|; a union bound gives P(R_cascade > α) ≤ δ.
  - *Results:*
    - TL;DR at 1−α = 0.9: coverage 55.7%; the guarantee held in 90.8% of runs; GPT-4 alone met it in 0.0%.
    - ChatArena at 0.85: coverage 63.2%, guarantee success 91.0%, empirical agreement 85.8%. GPT-4 alone reached about 77.8–78.5%, at roughly 43% lower relative API cost.
    - ChatArena at 0.8: 80.2% agreement at 77.6% coverage.
  - *Calibration (Table 1, GPT-4-turbo, AlpacaEval):* predictive probability ECE 0.217 / AUROC 0.642; verbalized confidence 0.215 / 0.550; Simulated Annotators 0.095 / 0.723.
  - *Implication:* this is the closest published template for the team's accept/reject/escalate verifier, and its calibration step is the "Clopper-Pearson + fixed-sequence" procedure recommended in Q6. — [arXiv](https://arxiv.org/abs/2407.18370); details from [arXiv HTML v1](https://arxiv.org/html/2407.18370v1)
- **"Margin-Adaptive Confidence Ranking for Reliable LLM Judgement"**, Jin et al., 2026, ICML 2026 (arXiv comment), arXiv:2605.15416 (ID verified).
  - Critique: Trust or Escalate relies on "the assumption that the model's estimated confidence is monotonic with respect to human-disagreement risk", which "may be violated".
  - Method: learns a dedicated confidence estimator (simulated-annotator diversity plus margin-based ranking) with generalization guarantees, and plugs it into fixed-sequence testing.
  - Implication: a 2026 follow-up that supports learning the confidence score rather than using heuristic ones. — [arXiv](https://arxiv.org/abs/2605.15416)
- **"SCOPE: Selective Conformal Optimized Pairwise LLM Judging"**, Badshah et al., 2026, ICML 2026 (arXiv comment), arXiv:2602.13110 (ID verified).
  - Method: calibrates an acceptance threshold so that "under exchangeability, the error rate among non-abstained judgments is at most a user-specified level α". Its uncertainty signal is Bidirectional Preference Entropy, which queries both response orders to neutralize position bias.
  - Results: "empirical FDR ≈ 0.097–0.099 at α = 0.10", accepting "up to 2.4× more judgments" than vanilla baselines.
  - Implication: a good model for reporting realized risk vs target α. — [arXiv](https://arxiv.org/abs/2602.13110)
- **"Judge, Retrieve, or Abstain: Uncertainty-Guarded LLM Judging with Provable Risk Guarantees"**, Badshah et al., 2026, COLM 2026 (arXiv comment "Accepted at Conference on Language Modelling 2026"), arXiv:2608.17994 (ID verified).
  - Method: calibrates uncertainty thresholds on a held-out set to bound the false discovery rate among accepted verdicts. Uncertain cases trigger tool retrieval first and abstention (human review) second.
  - Implication: a three-way judge → gather evidence → escalate design that is structurally the team's "missing evidence → escalate" path. — [arXiv](https://arxiv.org/abs/2608.17994)
- **"Black-box Uncertainty Quantification Method for LLM-as-a-Judge"**, Wagner et al., 2024, arXiv preprint (no venue per Semantic Scholar), arXiv:2410.11594 (ID verified).
  - Method: cross-evaluates the judge's generated assessments against all possible ratings, builds a "confusion matrix based on token probabilities", and derives high- or low-uncertainty labels.
  - Finding: reports "a strong correlation between the accuracy of LLM evaluations and the derived uncertainty scores". (Exact numbers were not read.) — [arXiv](https://arxiv.org/abs/2410.11594)
- **"Analyzing Uncertainty of LLM-as-a-Judge: Interval Evaluations with Conformal Prediction"**, Sheng et al., 2025, EMNLP 2025 (arXiv comment; Semantic Scholar pp. 11286–11328), arXiv:2509.18658 (ID verified).
  - Method: split-conformal prediction intervals for judge scores from a single run, with "ordinal boundary adjustment for discrete rating tasks" and an interval-midpoint score as a low-bias alternative to the raw score. It shows valid coverage.
  - Implication: the citation for interval-valued judge outputs. — [arXiv](https://arxiv.org/abs/2509.18658)
- **"Overconfidence in LLM-as-a-Judge: Diagnosis and Confidence-Driven Solution"**, Tian et al., 2025, arXiv preprint, arXiv:2508.06225 (ID verified; venue UNVERIFIED).
  - Findings: identifies an "Overconfidence Phenomenon" in which judge "predicted confidence significantly overstates actual correctness". It introduces the TH-Score metric and the LLM-as-a-Fuser ensemble.
  - Implication: a judge-specific overconfidence citation. — [arXiv](https://arxiv.org/abs/2508.06225)
- **"Calibrating LLM-Based Evaluator"**, Liu et al., 2023, arXiv:2309.13308 (ID verified; venue **UNVERIFIED**).
  - Content: an early work on aligning LLM evaluator scores with human judgments, i.e., calibration in the "agreement" sense. — [arXiv](https://arxiv.org/abs/2309.13308)
- **"Can You Trust LLM Judgments? Reliability of LLM-as-a-Judge"**, Schroeder et al., 2024, arXiv:2412.12509 (ID verified; venue UNVERIFIED).
  - Content: argues that single-shot judge outputs can be unreliable and studies reliability across repeated samplings.
  - Implication: supports sampling the judge several times. — [arXiv](https://arxiv.org/abs/2412.12509)
- **"A Survey on LLM-as-a-Judge"**, Gu et al., 2024 (v6 2025), arXiv preprint, arXiv:2411.15594 (ID verified). The general judge survey. — [arXiv](https://arxiv.org/abs/2411.15594)
- **"Conformal Alignment: Knowing When to Trust Foundation Models with Guarantees"**, Gui et al., 2024, NeurIPS 2024 (Semantic Scholar), arXiv:2405.10301 (ID verified).
  - Method: trains an "alignment predictor" on reference data with ground-truth alignment status, then selects new units whose scores exceed a data-dependent conformal threshold. It guarantees that "on average, a prescribed fraction of selected units indeed meet the alignment criterion" (FDR control via conformal p-values).
  - Implication: an alternative guarantee for the "accept" decision (FDR among accepted). — [arXiv](https://arxiv.org/abs/2405.10301)
- **Prediction-powered inference (cheap judge plus a few human labels)**
  - **"Prediction-Powered Inference"**, Angelopoulos et al., 2023, arXiv:2301.09633 (ID verified). The *Science* 2023 venue named in the brief was **not re-confirmed in this session** (both DBLP and Semantic Scholar DOI lookups were rate-limited).
    - Method: combines model predictions on a large unlabeled set with a small labeled set, using a "rectifier" (mean of human-label minus prediction) to get valid confidence intervals regardless of prediction quality. — [arXiv](https://arxiv.org/abs/2301.09633)
  - **"PPI++: Efficient Prediction-Powered Inference"**, Angelopoulos et al., 2023, arXiv preprint, arXiv:2311.01453 (ID verified). Adds a tuning weight so PPI is never worse than using labels alone. — [arXiv](https://arxiv.org/abs/2311.01453)
  - **"AutoEval Done Right: Using Synthetic Data for Model Evaluation"**, Boyeau et al., 2024, ICML per Semantic Scholar (year **UNVERIFIED**; arXiv v3 of June 2026 is labeled "camera-ready"), arXiv:2403.07008 (ID verified). PPI-style autoevaluation that "increase[s] the effective human-labeled sample size by up to 50% on experiments with GPT-4". — [arXiv](https://arxiv.org/abs/2403.07008)
  - **"Prediction-Powered Ranking of Large Language Models"**, Chatzi et al., 2024, NeurIPS 2024 (arXiv comment), arXiv:2402.17826 (ID verified). Builds rank-sets with coverage guarantees from a few human comparisons plus many LLM-judge comparisons. — [arXiv](https://arxiv.org/abs/2402.17826)
  - **"Stratified Prediction-Powered Inference for Hybrid Language Model Evaluation"**, Fisch et al., 2024, arXiv:2406.04291 (ID verified; venue **UNVERIFIED**). Stratifies PPI by strata such as confidence bins to tighten intervals. — [arXiv](https://arxiv.org/abs/2406.04291)
  - **"Regression for the Mean: Auto-Evaluation and Inference with Few Labels through Post-hoc Regression"**, Eyre et al., 2024, ICML 2025 (arXiv comment), arXiv:2411.12665 (ID verified; this is the current arXiv title). — [arXiv](https://arxiv.org/abs/2411.12665)
  - **"Can Unconfident LLM Annotations Be Used for Confident Conclusions?"**, Gligorić et al., 2024, NAACL 2025 (arXiv comment), arXiv:2408.15204 (ID verified). "Confidence-Driven Inference" uses LLM confidence to choose *which* items get human labels, keeps confidence intervals valid, and reduces needed human annotations "by over 25%". This is the closest statistical analogue of "escalate the unsure ones to humans". — [arXiv](https://arxiv.org/abs/2408.15204)
  - **"Limits to scalable evaluation at the frontier..."**, Dorner et al., ICLR 2025 (see Q2). At most 2× label savings when the judge is no better than the evaluated system. — [arXiv](https://arxiv.org/abs/2410.13341)
- **"Transport-Safe Evaluation of LLM Agents: Trajectory-Dependent Judge Error and Anytime-Valid Auditing"**, Ameur et al., 2026, accepted at ICAART 2027 (arXiv comment), arXiv:2611.30742 (ID verified from the arXiv page).
  - Argument: if judge error depends on the trajectory, one global judge error rate reused across agents biases corrected success rates.
  - Results: a scalar oracle-calibrated correction had maximum bias 0.245 and recovered the full ranking in 0/250 replications. AIPW with random human audits kept bias below 0.003 with coverage of 0.939–0.950. It also gives an e-process confidence sequence for adaptive auditing.
  - Implication: very recent and directly about agent-trajectory judges; it supports random audits plus doubly robust estimation. — [arXiv](https://arxiv.org/abs/2611.30742)
- **Agent-trajectory judges (accuracy context)**
  - **"AgentRewardBench: Evaluating Automatic Evaluations of Web Agent Trajectories"**, Lù et al., 2025, arXiv:2504.08942 (ID verified). The COLM 2025 venue is **UNVERIFIED**: it appeared only in a search summary.
    - Content: 1,302 expert-reviewed trajectories (success, side effects, repetition) across 5 benchmarks and 4 agent LLMs. Of 12 LLM judges, "no single LLM excels across all benchmarks", and rule-based evaluation "tends to underreport the success rate". — [arXiv](https://arxiv.org/abs/2504.08942)
  - **"Autonomous Evaluation and Refinement of Digital Agents"**, Pan et al., 2024, COLM 2024 (arXiv comment), arXiv:2404.06474 (ID verified). An early VLM/LLM evaluator of web and device agent trajectories. — [arXiv](https://arxiv.org/abs/2404.06474)

### Inferences
- The team's verifier is a selective judge. Trust or Escalate, SCOPE, Judge-Retrieve-Abstain and Margin-Adaptive all use the same statistical core: a held-out labeled set and a threshold with a finite-sample bound on error among accepted items. Reporting the team's method in that vocabulary ("selective evaluation with guaranteed false-accept rate") makes it legible to a TA.
- The Simulated Annotators idea transfers to trajectories by running the judge N times with different few-shot exemplars (or rubrics) and averaging verdict probabilities. This is both an ensemble and a calibration fix: it halved ECE in Jung et al.
- If the team also reports an aggregate agent success rate, PPI with random human audits (Angelopoulos 2023; Ameur 2026) is the valid way to do it. Dorner 2025 explains why the human labels cannot be dropped.

### Gaps
- No paper found applies Trust-or-Escalate-style guarantees to web-agent trajectory judging specifically. The closest is Ameur 2026, which is about estimating success rates, not per-trajectory accept/escalate.
- The exact PPI venue (Science 2023) and AgentRewardBench venue (COLM 2025) were not confirmed this session.

---

## Q5. Selective prediction and deferral theory

### Takeaway
"Accept/reject/escalate" is selective prediction (a reject option) when the rejector is a threshold on a confidence score. It is learning to defer (L2D) when the rejector is learned jointly with knowledge of the human's accuracy and cost. The established evaluation objects are:
- the risk-coverage curve and its area (AURC/E-AURC; AUGRC is a 2024 refinement);
- selective risk at fixed coverage, or coverage at fixed risk;
- guaranteed-risk threshold selection (Geifman & El-Yaniv 2017).

Budgeted deferral is studied as "triage under a budget" and, in AI control, as a fixed audit budget. Both are ways to avoid inventing cost ratios.

### Cited Findings
- **"Selective Classification for Deep Neural Networks"**, Geifman et al., 2017, NeurIPS 2017 (Semantic Scholar), arXiv:1705.08500 (ID verified).
  - Method: given a trained network and a desired risk, constructs a selective classifier that rejects as needed "to grant the desired risk (with high probability)". This is the SGR algorithm, which uses binomial tail bounds.
  - Result: "2% error in top-5 ImageNet classification can be guaranteed with probability 99.9%, and almost 60% test coverage".
  - Implication: the original "guaranteed selective risk" method; Trust or Escalate compares against it. — [arXiv](https://arxiv.org/abs/1705.08500)
- **"Bias-Reduced Uncertainty Estimation for Deep Neural Classifiers"**, Geifman et al., 2018/2019, ICLR 2019 (arXiv comment), arXiv:1805.08206 (ID verified).
  - Content: the standard citation for the AURC and excess-AURC (E-AURC) metrics derived from risk-coverage curves. — [arXiv](https://arxiv.org/abs/1805.08206)
- **"Overcoming Common Flaws in the Evaluation of Selective Classification Systems"**, Traub et al., 2024, NeurIPS 2024 (Semantic Scholar), arXiv:2407.01032 (ID verified).
  - Method: defines 5 requirements for multi-threshold selective-classification metrics, shows current ones fail them, and proposes AUGRC, interpretable as "the average risk of undetected failures".
  - Finding: AUGRC changes metric rankings "on 5 out of the 6 data sets".
  - Implication: report AUGRC alongside AURC. — [arXiv](https://arxiv.org/abs/2407.01032)
- **"Predict Responsibly: Improving Fairness and Accuracy by Learning to Defer"**, Madras et al., 2017/2018, NeurIPS 2018 (arXiv comment), arXiv:1711.06664 (ID verified).
  - Content: introduces learning to defer, where the model's deferral policy accounts for the downstream human decision-maker rather than only its own confidence. — [arXiv](https://arxiv.org/abs/1711.06664)
- **"Consistent Estimators for Learning to Defer to an Expert"**, Mozannar et al., 2020, ICML 2020 (arXiv comment), arXiv:2006.01862 (ID verified).
  - Content: a consistent surrogate loss for jointly learning a classifier and a rejector that defers to an expert. This is the standard L2D theory citation. — [arXiv](https://arxiv.org/abs/2006.01862)
- **"Who Should Predict? Exact Algorithms For Learning to Defer to Humans"**, Mozannar et al., 2023, AISTATS 2023 (arXiv comment), arXiv:2301.06197 (ID verified).
  - Content: exact (mixed-integer) algorithms for learning to defer, with analysis of when surrogate approaches fail. — [arXiv](https://arxiv.org/abs/2301.06197)
- **"Differentiable Learning Under Triage"**, Okati et al., 2021, arXiv:2103.08902 (ID verified; venue **UNVERIFIED**).
  - Content: jointly learns a predictor and a triage policy that decides which instances go to humans, under a constraint on how many can be deferred (a human-workload budget).
  - Implication: the deferral-under-budget citation. — [arXiv](https://arxiv.org/abs/2103.08902)
- **"Know Your Limits: A Survey of Abstention in Large Language Models"**, Wen et al., 2024, TACL (arXiv comment "TACL 2024"), arXiv:2407.18418 (ID verified).
  - Content: a survey of abstention in LLMs from the query, model and human-value perspectives, with abstention evaluation methods.
  - Implication: the LLM abstention survey to cite. — [arXiv](https://arxiv.org/abs/2407.18418)
- **"AI Control: Improving Safety Despite Intentional Subversion"**, Greenblatt et al., 2023/2024, ICML 2024 (arXiv comment links the ICML OpenReview version), arXiv:2312.06942 (ID verified).
  - Content: protocols in which a limited budget of trusted, high-quality (human-proxy) auditing is spent on the outputs flagged as most suspicious by a trusted monitor.
  - Implication: the source of the "audit budget" framing. Fix the fraction of items a human can review and evaluate the policy at that budget instead of inventing costs. — [arXiv](https://arxiv.org/abs/2312.06942)
- **"Ctrl-Z: Controlling AI Agents via Resampling"**, Bhatt et al., 2025, arXiv preprint, arXiv:2504.10374 (ID verified via Semantic Scholar title match).
  - Content: "the first control evaluation performed in an agent environment" (BashBench, 257 multi-step sysadmin tasks), introducing resample protocols that take extra samples of suspicious actions.
  - Implication: an audit-budget methodology for multi-step agent trajectories. — [arXiv](https://arxiv.org/abs/2504.10374)
- **"LEASH: Uncertainty-Aware Weak-to-Strong Escalation and Oversight for Computer-Use Agents"**, Wang et al., 2026, arXiv preprint (15 Oct 2026; no venue listed), arXiv:2610.22280 (ID verified from the arXiv page).
  - Method: escalates from a weak to a strong computer-use agent using hidden-state uncertainty.
  - Results: outperforms *random escalation at matched escalation rates* by 6.55–11.94 points on OSWorld. With Qwen3.5-35B-A3B it reaches 73.66% success vs 72.90% for always-on Claude Opus 5, with 19.2% lower inference cost.
  - Implication: shows the "matched escalation rate vs random" baseline, a cost-free way to evaluate deferral. — [arXiv](https://arxiv.org/abs/2610.22280)

### Inferences
- The team's accept/reject/escalate rule is a two-threshold selective classifier.
- The literature-standard evaluation is to sweep thresholds and plot (a) the false-accept rate among accepted items vs coverage (fraction not escalated) and (b) the escalation rate vs overall error. Report AURC/AUGRC as summaries.
- Then report the operating point chosen by a guarantee procedure (Q6) or by a fixed review budget, e.g., "humans can review 20% of runs", in the spirit of AI-control audit budgets.
- The classic decision-theoretic cost rule (Chow-style: escalate when expected error cost exceeds review cost) can be shown as one point on that curve, with a sensitivity sweep over cost ratios.

### Gaps
- Chow (1970), "On optimum recognition error and reject tradeoff" (IEEE Trans. Inf. Theory), and El-Yaniv & Wiener (2010, JMLR) are the classic reject-option references. Their metadata could not be confirmed this session (DBLP and Semantic Scholar DOI lookups failed), so cite them as **UNVERIFIED** or omit.
- No paper found studies L2D specifically for LLM judges of agent trajectories with human-review budgets.

---

## Q6. Conformal prediction and risk control: setup, explanation and evaluation (with the CRC formula)

### Takeaway
There are two families of distribution-free threshold calibration:
1. **Conformal risk control (CRC)** controls the *expected* loss at the chosen threshold: E[L_{n+1}(λ̂)] ≤ α. It averages over the calibration draw and the test point, and needs a loss that is monotone in λ and bounded by B.
2. **RCPS / Learn-then-Test (LTT)** gives a *high-probability* guarantee: P(R(λ̂) ≤ α) ≥ 1 − δ. Each candidate λ gets a confidence bound or p-value (Hoeffding, Hoeffding-Bentkus, or exact binomial/Clopper-Pearson), and multiple testing (e.g., fixed-sequence) keeps the family-wise error at δ. Trust or Escalate uses the exact binomial bound with fixed-sequence testing.

Both need exchangeability of calibration and test units. Using tasks (not items) as the unit is correct when items within a task are dependent, and hierarchical-conformal work formalizes this.

For a short student report, the Clopper-Pearson + fixed-sequence procedure is easier to justify and matches the quantity a reviewer cares about. CRC is fine if it is explained with the "one extra test point" argument below and the expectation-only nature of its guarantee is stated.

### Cited Findings
- **"A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification"**, Angelopoulos et al., 2021 (v6 Dec 2022), arXiv:2107.07511 (ID verified; the journal version in *Foundations and Trends in ML* is **UNVERIFIED** this session).
  - Content: the standard tutorial on split conformal prediction, conformal risk control and distribution shift, with code.
  - Implication: the tutorial citation to give the TA. — [arXiv](https://arxiv.org/abs/2107.07511)
- **"Distribution-Free, Risk-Controlling Prediction Sets"** (RCPS), Bates et al., 2021, *Journal of the ACM* 68(6), Article 43, DOI 10.1145/3478535 (venue confirmed via search result), arXiv:2101.02703 (ID verified).
  - Method: uses a holdout set and an upper confidence bound on risk to pick the set-size parameter. With high probability, the expected loss on future points is below the target.
  - Implication: the original high-probability risk-control paper. — [arXiv](https://arxiv.org/abs/2101.02703); [J. ACM via search](https://statistics.wharton.upenn.edu/?p=3850)
- **"Learn then Test: Calibrating Predictive Algorithms to Achieve Risk Control"**, Angelopoulos et al., 2021 (v5 Sep 2022), arXiv:2110.01052 (ID verified; the journal version is **UNVERIFIED**, since search found only the arXiv version).
  - Method: frames risk control as multiple hypothesis testing. For each λ, test H_λ: R(λ) > α with a valid p-value (e.g., from Hoeffding or a binomial bound) and select λs with family-wise error control (Bonferroni, fixed-sequence, etc.). It has "explicit finite-sample guarantees" for bounded risks, with no monotonicity requirement.
  - Implication: this is what the team's LTT variant should cite; it also covers non-monotone risks. — [arXiv](https://arxiv.org/abs/2110.01052)
- **"Conformal Risk Control"**, Angelopoulos, Bates, Fisch, Lei and Schuster (Angelopoulos et al.), 2022 (arXiv v4 June 2025), **ICLR 2024**, arXiv:2208.02814 (ID verified).
  - Venue: confirmed on the ICLR 2024 proceedings page and the ICLR virtual poster page (spotlight poster).
  - Definition: λ̂ = inf{λ : (n/(n+1))·R̂_n(λ) + B/(n+1) ≤ α}, with R̂_n the mean calibration loss (λ̂ = λ_max if the set is empty).
  - Theorem 1: if the losses L_i are exchangeable, non-increasing and right-continuous in λ, L_i(λ_max) ≤ α, and sup L_i ≤ B, then E[L_{n+1}(λ̂)] ≤ α.
  - Theorem 2 (i.i.d., no jumps): E[L_{n+1}(λ̂)] ≥ α − 2B/(n+1), so the method is tight to O(1/n).
  - Proposition 1: for non-monotone losses, risk "can be pushed arbitrarily close to B".
  - Corollary 1: the fix is to replace each loss by its running supremum sup_{λ′≥λ} L_i(λ′), which is powerful only if the loss is near-monotone.
  - The paper states that it "has a guarantee in expectation", unlike high-probability methods such as RCPS and LTT.
  - Implication: this is exactly the team's formula with B = 1. — [arXiv](https://arxiv.org/abs/2208.02814); [ICLR 2024 proceedings](https://proceedings.iclr.cc/paper_files/paper/2024/hash/f3549ef9b5ff520a7e41ff3cc306ab2b-Abstract-Conference.html); theorem and proof details from [arXiv HTML v4](https://arxiv.org/html/2208.02814v4)
- **"Conformal Prediction Under Covariate Shift"**, Tibshirani et al., 2019, arXiv:1904.06019 (ID verified; the NeurIPS 2019 venue is **UNVERIFIED** this session).
  - Method: weighted conformal prediction (likelihood-ratio weights) for when test covariates shift but P(Y|X) stays fixed.
  - Implication: relevant if the test tasks come from different websites or task families than the calibration tasks. — [arXiv](https://arxiv.org/abs/1904.06019)
- **"Conformal prediction beyond exchangeability"**, Barber et al., 2022/2023, arXiv:2202.13415 (ID verified; the *Annals of Statistics* venue is **UNVERIFIED** this session).
  - Content: weighted conformal methods whose coverage gap is bounded by how far the data are from exchangeable.
  - Implication: cite this if exchangeability across tasks is questionable. — [arXiv](https://arxiv.org/abs/2202.13415)
- **Group / Mondrian conditional guarantees**
  - **"With Malice Towards None: Assessing Uncertainty via Equalized Coverage"**, Romano et al., 2019, arXiv:1908.05428 (ID verified; venue **UNVERIFIED**). Group-conditional (Mondrian-style) conformal: calibrate separately per group so that coverage holds within each group. — [arXiv](https://arxiv.org/abs/1908.05428)
  - **"Conformal Prediction With Conditional Guarantees"**, Gibbs et al., 2023 (v4 2024), arXiv:2305.12616 (ID verified; journal venue **UNVERIFIED**). Coverage guarantees conditional on a user-chosen class of covariate shifts or groups, interpolating between marginal and conditional coverage. — [arXiv](https://arxiv.org/abs/2305.12616)
  - Implication: per-website or per-task-type thresholds (Mondrian) are the principled way to get "the guarantee holds within each website", at the cost of fewer calibration tasks per group.
- **Exchangeable units and hierarchical data** (justifies "tasks as the exchangeable unit")
  - **"Distribution-Free Prediction Sets for Two-Layer Hierarchical Models"**, Dunn et al., 2018 (v4 2022), accepted to *JASA* (arXiv comment), arXiv:1809.07441 (ID verified). "The validity of conformal prediction hinges on the exchangeability of the data, which does not hold when groups of observations come from distinct distributions"; it proposes pooling and subsampling (one observation per group) fixes. — [arXiv](https://arxiv.org/abs/1809.07441)
  - **"Distribution-free inference with hierarchical data"**, Lee et al., 2023 (v4 2025), arXiv:2306.06342 (ID verified; venue **UNVERIFIED**). Derives "a hierarchical form of exchangeability" that extends conformal prediction to grouped data. — [arXiv](https://arxiv.org/abs/2306.06342)
  - **"Generalized Hierarchical Conformal Prediction"**, Mallick et al., 2026, arXiv:2608.15500 (ID verified). Extends hierarchical conformal prediction to prediction for a partially observed new group. — [arXiv](https://arxiv.org/abs/2608.15500)
  - **"SymmPI: Predictive Inference for Data with Group Symmetries"**, Dobriban et al., 2023, arXiv:2312.16160 (ID verified). A general group-symmetry framework that includes hierarchical exchangeability. — [arXiv](https://arxiv.org/abs/2312.16160)
- **"Selection by Prediction with Conformal p-values"**, Jin et al., 2022, JMLR (arXiv comment), arXiv:2210.01408 (ID verified).
  - Content: conformal p-values with Benjamini–Hochberg select test units whose outcome exceeds a threshold, with FDR control.
  - Implication: this is the theory behind "accept only items certified good" (Conformal Alignment, Q4). — [arXiv](https://arxiv.org/abs/2210.01408)
- **Conformal methods for LLMs**
  - **"Conformal Language Modeling"**, Quach et al., 2023, ICLR 2024 (arXiv comment), arXiv:2306.10193 (ID verified). Samples generations until a calibrated stopping rule guarantees that at least one acceptable output is in the set (LTT-based), with rejection of low-quality samples. — [arXiv](https://arxiv.org/abs/2306.10193)
  - **"Language Models with Conformal Factuality Guarantees"**, Mohri et al., 2024, arXiv:2402.10978 (ID verified; the ICML 2024 venue is **UNVERIFIED** this session). Backs off output claims until a conformal guarantee holds that the retained claims are all correct with probability ≥ 1−α. — [arXiv](https://arxiv.org/abs/2402.10978)
  - **"Conformal Prediction with Large Language Models for Multi-Choice Question Answering"**, Kumar et al., 2023, ICML 2023 workshop (Neural Conversational AI TEACH; arXiv comment), arXiv:2305.18404 (ID verified). Split conformal on LLM option probabilities; set size tracks uncertainty. — [arXiv](https://arxiv.org/abs/2305.18404)
  - **"Conformal Prediction for Natural Language Processing: A Survey"**, Campos et al., 2024, arXiv:2405.01976 (ID verified; the TACL venue is **UNVERIFIED** this session). — [arXiv](https://arxiv.org/abs/2405.01976)
  - **"Large language model validity via enhanced conformal prediction methods"**, Cherian et al., 2024, NeurIPS 2024 (arXiv comment), arXiv:2406.09714 (ID verified). Conditional and level-adaptive conformal factuality filtering for LLMs. — [arXiv](https://arxiv.org/abs/2406.09714)
  - **"Mitigating LLM Hallucinations via Conformal Abstention"**, Abbasi-Yadkori et al., 2024, arXiv preprint, arXiv:2405.01563 (ID verified). Calibrates when an LLM should abstain using self-consistency-based scores with conformal risk control. — [arXiv](https://arxiv.org/abs/2405.01563)
  - **"API Is Enough: Conformal Prediction for Large Language Models Without Logit-Access"**, Su et al., 2024, arXiv:2403.01216 (ID verified; venue **UNVERIFIED**). Uses sample frequency (plus semantic similarity) as the nonconformity score for API-only LLMs. — [arXiv](https://arxiv.org/abs/2403.01216)
  - **"Black-Box Reliability Certification for AI Agents via Self-Consistency Sampling and Conformal Calibration"**, Mouzouni, 2026 (single author), arXiv:2602.21368 (ID verified; v2 Nov 2026 "revised after peer review").
    - Method: each query is answered K times; split-conformal calibration of the rank of an acceptable answer gives a "coverage-or-abstain" guarantee.
    - Results: reliability levels range from 66.5% to 96.8% across five benchmarks, and the "reliability level [is] given as an estimate with a Clopper-Pearson lower bound".
    - Implication: a 2026 example of reporting a point estimate plus a Clopper-Pearson bound. — [arXiv](https://arxiv.org/abs/2602.21368)

### Inferences

**Where the CRC inequality comes from (one paragraph for the report):**
Line the n calibration tasks and the one future test task up as n+1 cards. Exchangeability means the test task is equally likely to be any of the n+1 cards. Suppose we could see all n+1 losses and chose the most permissive threshold λ′ whose average loss over all n+1 cards is at most α. Then the expected loss of a uniformly random card, and therefore of the test card, would be at most α. We cannot see the test card's loss, so we pessimistically assume it is the worst possible value B. The (n+1)-card average then becomes (n·R̂_n(λ) + B)/(n+1) = (n/(n+1))·R̂_n(λ) + B/(n+1). Requiring this pessimistic average to be ≤ α can only make our threshold λ̂ at least as strict as the oracle's λ′. Because the loss only decreases as the threshold gets stricter (monotonicity), the test task's loss at λ̂ is no larger than at λ′. Its expectation is therefore ≤ α. The B/(n+1) term is the "price of one unseen point". It vanishes as n grows, and Theorem 2 shows the method wastes at most 2B/(n+1). The formula is the oracle-plus-worst-case argument of Angelopoulos et al., not something "pulled out of thin air".

Two caveats to state:
- (i) The guarantee is *in expectation* over both the calibration draw and the test task. It is not "with 95% confidence for this calibration set".
- (ii) With B = 1 and the team's n = 116 tasks, even zero calibration errors require α ≥ 1/117 ≈ 0.0085. The rule is only valid if the loss is monotone in λ. A combined cost such as 10·FA + 1·FR + 0.25·review is *not* monotone in a single acceptance threshold, because review cost rises as the threshold tightens. Proposition 1 of the CRC paper says CRC can then fail arbitrarily. Control the false-accept loss alone, or use the running-supremum fix, or use LTT.

**Contrast with the Clopper-Pearson / fixed-sequence approach (Trust or Escalate, LTT-style):**
1. For each candidate threshold λ, from strictest to most permissive, count the m(λ) calibration tasks the verifier would accept and the k(λ) of those that humans say are wrong.
2. Compute the exact one-sided (1−δ) Clopper-Pearson upper bound U(λ) on the false-accept rate among accepted tasks.
3. Walk from the strictest threshold toward more permissive ones and stop just before the first λ whose U(λ) exceeds α. Fixed-sequence testing needs no multiplicity correction because the order is fixed in advance.
4. Guarantee: with probability ≥ 1−δ over the calibration set, the false-accept rate among accepted tasks at λ̂ is ≤ α. This is Theorem 1 of Jung et al. (ICLR 2025).

Why this is easier to justify in a short report:
- Every step is a textbook binomial confidence interval.
- The guarantee reads naturally ("with 95% confidence, at most α of the runs we auto-accept are wrong").
- It controls the *conditional* error among accepted items, P(wrong | accepted), which is what a reviewer means by "false-accept rate". CRC with a 0/1 loss 1{accepted and wrong} controls the *joint* rate P(accepted and wrong), a smaller and less intuitive quantity.
- It does not need a monotone loss.

Cost and data efficiency: Clopper-Pearson is conservative with small m. With zero errors among m accepted tasks, the 95% upper bound is 1 − 0.05^(1/m) ≈ 3/m: 9.5% at m = 30, 5.8% at m = 50, and 2.6% at m = 116. So 116 calibration tasks cannot certify very small α. This arithmetic should be shown in the report.

Recommendation: present Clopper-Pearson + fixed-sequence (LTT) as the primary guarantee. Present CRC as a secondary, expectation-level variant with the paragraph above.

**Evaluation of either guarantee:**
- Repeat random task-level calibration/test splits many times (e.g., 500–1,000).
- Report the distribution of realized false-accept rate and coverage on test tasks.
- Report the fraction of splits in which realized risk exceeded α. For LTT this should be ≤ about δ; for CRC the *mean* realized risk should be ≤ α.
- This mirrors Trust or Escalate's "guarantee success rate" and SCOPE's "empirical FDR ≈ 0.097–0.099 at α = 0.10".

### Gaps
- Journal venues for the Gentle Introduction, LTT, Tibshirani 2019, Barber 2023, Romano 2019/2020, Gibbs 2023, Mohri & Hashimoto 2024 and Campos 2024 were not confirmed this session (DBLP was rate-limited). Cite the arXiv IDs, which are verified.
- Vovk's original "Mondrian conformal predictor" reference was not verified; use Romano 2019 and Gibbs 2023 for group-conditional guarantees instead.

---

## Q7. Uncertainty for LLM agents and planners that ask for help (including 2025–2026 web, GUI and computer-use agents, agent judges and reward models)

### Takeaway
Robotics established conformal "ask for help when the prediction set is not a singleton" (KnowNo, CoRL 2023; Introspective Planning, NeurIPS 2024). Since 2025, agent UQ has become its own subfield. Key results:
- Agents are strongly overconfident about their own success (22% actual vs 77% predicted in Kaddour 2026).
- Evidence tools such as web search *increase* overconfidence (Xuan 2026).
- Step-level calibration does not imply trajectory-level calibration (Lin 2026).
- Black-box self-consistency over resampled trajectories is often the strongest UQ family, while reflexive self-assessment is the best low-cost baseline (Bouchard 2026).
- Trajectory-level conformal risk control and escalation methods exist (ToolChain-CRC 2026; LEASH 2026).
- Process reward models (agent and step judges) are miscalibrated and fixable by quantile regression (NeurIPS 2025).

### Cited Findings
- **Foundational "ask for help" planners**
  - **"Robots That Ask For Help: Uncertainty Alignment for Large Language Model Planners"** (KnowNo), Ren et al., 2023, CoRL 2023 oral (arXiv comment), arXiv:2307.01928 (ID verified).
    - Method: KnowNo "builds on the theory of conformal prediction to provide statistical guarantees on task completion while minimizing human help". The LLM scores multiple-choice plan options, a calibrated prediction set is formed, and the robot asks for help when the set contains more than one option.
    - Implication: the canonical "escalate when the conformal set is ambiguous" design. — [arXiv](https://arxiv.org/abs/2307.01928)
  - **"Introspective Planning: Aligning Robots' Uncertainty with Inherent Task Ambiguity"**, Liang et al., 2024, NeurIPS 2024, arXiv:2402.06529 (ID verified). Retrieval of introspective reasoning examples plus conformal prediction "achieves tighter confidence bounds, maintaining statistical success guarantees while minimizing unnecessary user clarification requests". — [arXiv](https://arxiv.org/abs/2402.06529)
- **Early language-agent UQ**
  - **"SAUP: Situation Awareness Uncertainty Propagation on LLM Agent"**, Zhao et al., 2024, arXiv preprint (Semantic Scholar lists arXiv; any later venue **UNVERIFIED**), arXiv:2412.01033 (ID verified). Propagates per-step uncertainty with situational weights across a multi-step agent run, "achieving up to 20% improvement in AUROC" over final-step-only methods. — [arXiv](https://arxiv.org/abs/2412.01033)
  - **"Towards Uncertainty-Aware Language Agent"** (UALA), Han et al., 2024, Findings of ACL 2024, arXiv:2401.14016 (ID verified). Uses uncertainty to decide when to call tools, improving performance with fewer tool calls, and finds verbalized confidence unreliable (see Q1). — [arXiv](https://arxiv.org/abs/2401.14016)
- **Clarification questions and asking the user**
  - **"CLAM: Selective Clarification for Ambiguous Questions with Generative Language Models"**, Kuhn et al., 2022, arXiv preprint, arXiv:2212.07769 (ID verified). Detects ambiguous questions and asks a clarifying question only when needed. — [arXiv](https://arxiv.org/abs/2212.07769)
  - **"Clarify When Necessary: Resolving Ambiguity Through Interaction with LMs"**, Zhang et al., 2023, arXiv:2311.09469 (ID verified; venue UNVERIFIED). Decides when to ask by estimating ambiguity (e.g., disagreement over interpretations). — [arXiv](https://arxiv.org/abs/2311.09469)
  - **"Modeling Future Conversation Turns to Teach LLMs to Ask Clarifying Questions"**, Zhang et al., 2024, ICLR 2025 (arXiv comment), arXiv:2410.13788 (ID verified). — [arXiv](https://arxiv.org/abs/2410.13788)
  - **"Learning to Ask: When LLM Agents Meet Unclear Instruction"**, Wang et al., 2024, EMNLP 2025 (arXiv comment), arXiv:2409.00557 (ID verified). Tool-use agents facing unclear instructions should ask rather than guess. — [arXiv](https://arxiv.org/abs/2409.00557)
  - **"Tell Me More! Towards Implicit User Intention Understanding of Language Model Driven Agents"**, Qian et al., 2024, arXiv:2402.09205 (ID verified; venue UNVERIFIED). A benchmark for agents to elicit vague user intentions. — [arXiv](https://arxiv.org/abs/2402.09205)
- **GUI, mobile and web agents (2025–2026)**
  - **"OS-Kairos: Adaptive Interaction for MLLM-Powered GUI Agents"**, Cheng et al., 2025, Findings of ACL 2025 (arXiv comment), arXiv:2503.16465 (ID verified). Predicts a confidence score at each GUI step to decide whether to act or request human intervention, addressing "over-execution". — [arXiv](https://arxiv.org/abs/2503.16465)
  - **"Mobile-Aptus: Confidence-Driven Proactive and Robust Interaction in MLLM-based Mobile-Using Agents"**, Wu et al., 2026, accepted by IEEE/ACM TASLP (arXiv comment), arXiv:2605.28629 (ID verified). Finds that interactive agents "exhibit over-soliciting behavior" and adds a confidence-bias-correction stage. — [arXiv](https://arxiv.org/abs/2605.28629)
  - **"BrowseConf: Confidence-Guided Test-Time Scaling for Web Agents"**, Ou et al., 2025, arXiv preprint, arXiv:2510.23458 (ID verified). Verbalized confidence of search agents after long action sequences: "much higher task accuracy at high confidence while having near-zero accuracy when confidence is low". It uses confidence to decide whether to retry. — [arXiv](https://arxiv.org/abs/2510.23458)
  - **"WebUncertainty..."**, Zhang et al., 2026, arXiv:2604.17821 (see Q3). — [arXiv](https://arxiv.org/abs/2604.17821)
  - **"LEASH: Uncertainty-Aware Weak-to-Strong Escalation and Oversight for Computer-Use Agents"**, Wang et al., 2026, arXiv:2610.22280 (see Q5). Hidden-state uncertainty for step-level escalation on OSWorld; beats random escalation at matched rates by 6.55–11.94 points. — [arXiv](https://arxiv.org/abs/2610.22280)
- **Agent calibration and overconfidence (2026)**
  - **"Agentic Uncertainty Reveals Agentic Overconfidence"**, Kaddour et al., 2026, arXiv:2602.06948 (ID verified).
    - Findings: agents succeeding 22% of the time predict 77% success. "Pre-execution assessment with strictly less information tends to yield better discrimination than standard post-execution review". "Adversarial prompting reframing assessment as bug-finding achieves the best calibration."
    - Implication: for a post-hoc trajectory verifier, prompting the judge to *find the bug* may calibrate better than asking "did it succeed?". — [arXiv](https://arxiv.org/abs/2602.06948)
  - **"The Confidence Dichotomy: Analyzing and Mitigating Miscalibration in Tool-Use Agents"**, Xuan et al., 2026, arXiv:2601.07264 (ID verified). "Evidence tools (e.g., web search) systematically induce severe overconfidence", whereas verification tools (code interpreters) mitigate it. It proposes RL fine-tuning for calibration. — [arXiv](https://arxiv.org/abs/2601.07264)
  - **"Agentic Confidence Calibration"**, Zhang et al., 2026, arXiv:2601.15778 (ID verified). Holistic Trajectory Calibration extracts "process-level features ... across an agent's entire trajectory" into "a simple, interpretable model" and beats baselines in calibration and discrimination across eight benchmarks. This is the closest template for a trajectory-feature calibrator. — [arXiv](https://arxiv.org/abs/2601.15778)
  - **"Agentic Uncertainty Quantification"**, Zhang et al., 2026, arXiv:2601.15703 (ID verified). A dual-process framework that turns verbalized uncertainty into control signals (uncertainty-aware memory and reflection) for long-horizon agents. — [arXiv](https://arxiv.org/abs/2601.15703)
  - **"Beyond Single-Turn Confidence: Trajectory-Adapted Uncertainty Quantification for LLM Agents"**, Bouchard et al., 2026, arXiv:2608.11552 (ID verified).
    - Setup: five LLMs on BFCL-v4 and τ²-bench.
    - Findings: "token-probability scores are highly sensitive to the choice of aggregator used across turns, reflexive scores provide the strongest low-cost baseline ... and black-box self-consistency is often the strongest UQ family".
    - Implication: direct 2026 evidence for which signals to use on trajectories, and a caution that min/mean aggregation choices matter. — [arXiv](https://arxiv.org/abs/2608.11552)
  - **"Uncertainty Quantification for LLM Agents: A Taxonomy, an Evaluation Protocol, and an Empirical Study"**, Lin et al., 2026, arXiv:2609.07395 (ID verified). A three-axis taxonomy (what the uncertainty is, how it is estimated, where in the pipeline). It shows "with a simple counterexample" that step-level calibration does not imply trajectory-level calibration. — [arXiv](https://arxiv.org/abs/2609.07395)
  - **"Uncertainty Quantification in LLM Agents: Foundations, Emerging Challenges, and Opportunities"**, Oh et al., 2026, ACL 2026 Main (arXiv comment), arXiv:2602.05073 (ID verified). A general agent-UQ formulation and four challenges: estimator selection, heterogeneous entities, uncertainty dynamics, and lack of fine-grained benchmarks, analyzed on τ²-bench. — [arXiv](https://arxiv.org/abs/2602.05073)
  - **"Proper Scoring Rules for Agentic Uncertainty Quantification"**, Raghu et al., 2026, arXiv:2605.24756 (ID verified). Argues that AUROC, AUPRC, risk-coverage and Trajectory ECE "conflate ranking usefulness with probabilistic truthfulness", and proposes strictly proper Trajectory Proper Scores. — [arXiv](https://arxiv.org/abs/2605.24756)
- **Trajectory-level conformal and risk control for agents**
  - **"ToolChain-CRC: Conformal Risk Control for Agentic AI Under Retrieval and Tool-Use Drift"**, Opoku et al., 2026, arXiv:2606.18467 (ID verified). Builds step-level risk scores into a trajectory risk score and "calibrates an accept-or-intervene rule". It proves "trajectory-level risk control under exchangeable calibration runs" with a drift-aware extension and an anytime escalation alarm. Structurally the closest paper to the team's verifier. — [arXiv](https://arxiv.org/abs/2606.18467)
  - **"Adaptive Stopping for Multi-Turn LLM Reasoning"** (MiCP), Zhou et al., 2026, arXiv:2604.01413 (ID verified). The first conformal framework for multi-turn RAG/ReAct pipelines, allocating error budgets across turns. — [arXiv](https://arxiv.org/abs/2604.01413)
  - **"Conformal Constrained Policy Optimization for Cost-Effective LLM Agents"**, Si et al., 2025, arXiv:2511.11828 (ID verified). Online conformal routing between cheap and expensive models: "up to a 30% cost reduction ... without compromising reliability". — [arXiv](https://arxiv.org/abs/2511.11828)
  - **"Conformal Agent Error Attribution"**, Feng et al., 2026, arXiv:2605.06788 (ID verified). Conformal sets of contiguous trajectory steps containing the decisive error in multi-agent traces. — [arXiv](https://arxiv.org/abs/2605.06788)
  - **"Black-Box Reliability Certification for AI Agents..."**, Mouzouni, 2026, arXiv:2602.21368 (see Q6). — [arXiv](https://arxiv.org/abs/2602.21368)
- **Agent safety benchmarks with escalation/judging components**
  - **"BLINDSPOT: A Benchmark for Safety and Refusal Calibration in Long-Horizon Tool-Using Agents"**, Asif et al., 2026, arXiv:2609.16305 (ID verified). Over 2,500 long-horizon trajectories with five outcome labels, including "Indeterminate". A search summary (not the abstract) says it routes trajectories to human review when judges disagree or confidence is low; treat that detail as **UNVERIFIED**. — [arXiv](https://arxiv.org/abs/2609.16305)
  - **"ScopeBench: Do Agents Preserve Engagement Boundaries Under Goal Pressure?"**, Caldwell et al., 2026, AISec 2026 (arXiv comment), arXiv:2609.30325 (ID verified). Uses a deterministic verifier arm plus a judge arm for scope violations. Relevant to side-effect and scope detection rather than UQ. — [arXiv](https://arxiv.org/abs/2609.30325)
- **Agent judges and reward models**
  - **"Know What You Don't Know: Uncertainty Calibration of Process Reward Models"**, Park et al., 2025, NeurIPS 2025 (arXiv comment), arXiv:2506.09338 (ID verified). PRMs "tend to overestimate the success probability that a partial reasoning step will lead to a correct final answer". Quantile-regression calibration fixes this and enables instance-adaptive compute. — [arXiv](https://arxiv.org/abs/2506.09338)
  - **"RewardUQ: A Unified Framework for Uncertainty-Aware Reward Models"**, Yang et al., 2026, arXiv:2602.24040 (ID verified). Compares reward-model UQ methods on accuracy and calibration. — [arXiv](https://arxiv.org/abs/2602.24040)
  - **"Rewarding Doubt: A Reinforcement Learning Approach to Calibrated Confidence Expression of Large Language Models"**, Bani-Harouni et al., 2025, arXiv:2503.02623 (ID verified; venue UNVERIFIED). RL with a log-scoring-rule reward to train calibrated verbalized confidence. — [arXiv](https://arxiv.org/abs/2503.02623)
  - **AgentRewardBench** (Lù et al., 2025) and **Pan et al.** (COLM 2024): see Q4.

### Inferences
- For a verifier of recorded trajectories, the 2026 evidence ranks three signals as most promising:
  - (1) self-consistency across repeated judge passes (Bouchard 2026; Xiong 2024; Jung 2025);
  - (2) a reflexive or "find the bug" self-assessment prompt (Kaddour 2026);
  - (3) a simple calibrator on trajectory features (HTC, Zhang 2026; GCM).
- Token-probability aggregates (and the team's min/mean aggregation) are fragile to the aggregator choice.
- The team's verifier is a post-hoc instance of ToolChain-CRC's "accept-or-intervene" rule and of LEASH's escalation. Citing these shows the design is current.
- Web search and evidence tools inflate confidence (Xuan 2026). A judge that browses or reads noisy page content should therefore be expected to be overconfident.

### Gaps
- Most 2026 agent-UQ papers are preprints with no confirmed venue (exceptions: Oh et al. at ACL 2026, Zhang et al. survey at ACL 2026, SCOPE and Margin-Adaptive at ICML 2026, Judge-Retrieve-Abstain at COLM 2026, Mobile-Aptus at TASLP, ScopeBench at AISec 2026).
- No paper found reports ECE or AUROC of LLM judges on WebArena/AgentRewardBench trajectories with a selective guarantee. That combination appears to be open, and it is where the team's contribution sits.

---

## Q8. Which evaluation metrics should a "verifier that knows when it is unsure" report, and how should costs and budgets be set without inventing them?

### Takeaway
Report three layers:
1. **Calibration of the confidence score**: ECE (with bin count, debiased or smooth ECE, and a bootstrap CI given small n), Brier score, and a reliability diagram.
2. **Discrimination and selectivity**: AUROC for error detection, the risk-coverage curve, AURC/AUGRC, and selective risk at fixed coverages (or coverage at a fixed risk).
3. **Guarantee validity**: realized false-accept rate vs target α across many random task-level splits, plus the violation frequency vs δ.

Replace invented costs (10:1:0.25) with a full threshold sweep and either fixed human-review budgets (the AI-control "audit budget" idea) or a sensitivity analysis over cost ratios.

### Cited Findings
- **ECE and reliability diagrams**: standardized for deep nets by Guo et al. 2017 (ICML; arXiv:1706.04599). — [arXiv](https://arxiv.org/abs/1706.04599)
- **"Obtaining Well Calibrated Probabilities Using Bayesian Binning"**, Naeini et al., 2015, AAAI 2015 (Semantic Scholar; pp. 2901–2907; DOI 10.1609/aaai.v29i1.9602). The commonly cited origin of the ECE/MCE binning metrics, plus the BBQ recalibration method. — [DOI](https://doi.org/10.1609/aaai.v29i1.9602)
- **"Verified Uncertainty Calibration"**, Kumar et al., 2019, NeurIPS 2019 spotlight (arXiv comment), arXiv:1909.10155 (ID verified). Shows that binned calibration-error estimates can be biased and depend on binning, and proposes a scaling-binning calibrator with more sample-efficient error estimation.
  - Implication: with 116 to 381 items, report ECE with its CI and bin choice. — [arXiv](https://arxiv.org/abs/1909.10155)
- **"Measuring Calibration in Deep Learning"**, Nixon et al., 2019, arXiv:1904.01685 (ID verified; venue UNVERIFIED). Critiques ECE (binning, top-label only) and proposes adaptive and class-wise variants. — [arXiv](https://arxiv.org/abs/1904.01685)
- **"Smooth ECE: Principled Reliability Diagrams via Kernel Smoothing"**, Błasiok et al., 2023, arXiv:2309.12236 (ID verified; venue UNVERIFIED). A kernel-smoothed ECE with a principled reliability diagram, recommended for small samples. It is also used in 2026 updates of Yang et al.'s verbalized-confidence benchmark. — [arXiv](https://arxiv.org/abs/2309.12236)
- **Brier score / proper scoring rules**: the original references, Brier (1950, *Monthly Weather Review*) and Gneiting & Raftery (2007, *JASA*, "Strictly Proper Scoring Rules, Prediction, and Estimation"), could not be confirmed this session (**UNVERIFIED**). For an agent-specific proper-score argument, cite Raghu et al. 2026 (arXiv:2605.24756), which argues that AUROC, AUPRC, risk-coverage and Trajectory ECE do not elicit truthful success probabilities. — [arXiv](https://arxiv.org/abs/2605.24756)
- **AUROC for failure prediction**: used as the main discrimination metric for confidence signals by Xiong et al. 2024 (e.g., "0.522 to 0.605 in AUROC") and Jung et al. 2025 (Table 1). — [arXiv](https://arxiv.org/abs/2306.13063); [arXiv](https://arxiv.org/abs/2407.18370)
- **Risk-coverage, AURC and AUGRC**: Geifman et al. 2019 (ICLR; arXiv:1805.08206) and Traub et al. 2024 (NeurIPS; arXiv:2407.01032; AUGRC = "average risk of undetected failures"). — [arXiv](https://arxiv.org/abs/1805.08206); [arXiv](https://arxiv.org/abs/2407.01032)
- **Selective risk at fixed coverage / guaranteed risk**: Geifman & El-Yaniv 2017 report a guaranteed error with probability 99.9% at "almost 60% test coverage", the template for "risk @ coverage". — [arXiv](https://arxiv.org/abs/1705.08500)
- **Realized risk vs target α**:
  - Trust or Escalate reports coverage, empirical human agreement and "guarantee success rate" (the fraction of random runs meeting the target), e.g., 90.8% success at α = 0.1 on TL;DR. — [arXiv HTML](https://arxiv.org/html/2407.18370v1)
  - SCOPE reports "empirical FDR ≈ 0.097–0.099 at α = 0.10" plus coverage. — [arXiv](https://arxiv.org/abs/2602.13110)
  - Mouzouni 2026 reports a reliability estimate with a "Clopper-Pearson lower bound", plus abstention and silent-miss rates. — [arXiv](https://arxiv.org/abs/2602.21368)
- **Step vs trajectory calibration**: Lin et al. 2026 show step-level calibration does not imply trajectory-level calibration. Evaluate at the trajectory (task) level, the unit of the verdict. — [arXiv](https://arxiv.org/abs/2609.07395)
- **Budgets instead of invented costs**:
  - Fixed auditing budgets in AI control: Greenblatt et al., ICML 2024, arXiv:2312.06942; agent setting in Bhatt et al. 2025, arXiv:2504.10374.
  - Deferral under a human-workload constraint: Okati et al., arXiv:2103.08902.
  - Matched-escalation-rate comparisons against random escalation: LEASH, arXiv:2610.22280.
  - Budgeted, confidence-driven selection of items for human labeling with valid inference: Gligorić et al., NAACL 2025, arXiv:2408.15204.
  - — [arXiv](https://arxiv.org/abs/2312.06942); [arXiv](https://arxiv.org/abs/2504.10374); [arXiv](https://arxiv.org/abs/2103.08902); [arXiv](https://arxiv.org/abs/2610.22280); [arXiv](https://arxiv.org/abs/2408.15204)

### Inferences
- The TA's suggestion ("ablate/sweep decision thresholds") is the literature standard: risk-coverage curves and AURC are precisely the cost-free summary.
- The made-up 10:1:0.25 costs can stay as one illustrative operating point, but only alongside:
  - (a) the full sweep;
  - (b) results at fixed review budgets (e.g., 10%, 20%, 30% of runs escalated), reporting the false-accept and false-reject rates at each;
  - (c) a sensitivity plot of the chosen operating point over cost ratios. For example, vary the false-accept:review ratio from 2:1 to 100:1.
- For a three-way accept/reject/escalate rule, the decision-theoretic optimum (Chow-style) is: accept if p(success) ≥ 1 − c_review/c_FA; reject if p(success) ≤ c_review/c_FR; otherwise escalate. This holds only when p is calibrated, which is another reason to report ECE before using any cost rule. (This rule is derived from expected-cost comparison and is not quoted from a source; the Chow 1970 citation was not verified this session.)

### Gaps
- Brier 1950, Gneiting & Raftery 2007, Chow 1970 and Elkan 2001 ("The Foundations of Cost-Sensitive Learning", IJCAI) are standard but were not verified in this session. Mark them UNVERIFIED or verify them before citing.

---

## Recommended methodology: 3–5 uncertainty signals and an evaluation protocol for a careful 3-day study of an LLM judge of agent trajectories

### Takeaway
Use four cheap, black-box signals that the literature supports, plus one learned combiner:
1. verdict agreement across repeated or perturbed judge passes;
2. a Simulated-Annotators-style ensemble probability;
3. recalibrated verbalized confidence, kept as a baseline;
4. a "find the bug" adversarial self-assessment;
5. a logistic calibrator over these plus trajectory features.

Evaluate everything on task-level splits with calibration metrics, discrimination metrics, risk-coverage curves and fixed review budgets. Certify the auto-accept threshold with Clopper-Pearson + fixed-sequence testing (LTT/Trust-or-Escalate), with CRC as a secondary, expectation-level variant. Drop or validate the epistemic/aleatoric self-labels.

### Cited Findings
Justification for each choice:
- **Signal 1: verdict agreement / self-consistency** (k = 5–10 judge samples, verdict entropy or majority fraction). Best training-free family in QA (Xiong 2024; Farquhar 2024) and often the strongest family on agent trajectories (Bouchard 2026). — [arXiv](https://arxiv.org/abs/2306.13063); [DOI](https://doi.org/10.1038/s41586-024-07421-0); [arXiv](https://arxiv.org/abs/2608.11552)
- **Signal 2: Simulated-Annotators ensemble** (N = 3–5 prompts, each with K = 3–5 different human-labeled example trajectories; confidence = max over verdicts of the mean verdict probability). Roughly halved ECE and raised AUROC vs predictive probability and verbalized confidence for LLM judges (GPT-4-turbo AlpacaEval: ECE 0.095 vs 0.217, AUROC 0.723 vs 0.642). — [arXiv HTML](https://arxiv.org/html/2407.18370v1)
- **Signal 3: verbalized confidence, recalibrated** (Platt/isotonic/temperature fit on calibration tasks). Cheap, and sometimes well calibrated for RLHF models (Tian 2023), but overconfident raw (Xiong 2024; Groot 2024; Kaddour 2026). Keep it as the baseline the TA expects, showing before and after recalibration (Guo 2017). — [arXiv](https://arxiv.org/abs/2305.14975); [arXiv](https://arxiv.org/abs/2306.13063); [arXiv](https://arxiv.org/abs/2602.06948); [arXiv](https://arxiv.org/abs/1706.04599)
- **Signal 4: adversarial "find the failure" self-assessment** (ask the judge to list evidence that the run failed or caused side effects, then give P(success)). "Adversarial prompting reframing assessment as bug-finding achieves the best calibration" for agent success prediction (Kaddour 2026). Reflexive scores are the strongest low-cost baseline (Bouchard 2026). — [arXiv](https://arxiv.org/abs/2602.06948); [arXiv](https://arxiv.org/abs/2608.11552)
- **Signal 5 (combiner): a small trained correctness model.** Logistic regression on signals 1–4 plus trajectory features (number of steps, whether final-state evidence is present, judge rationale length), fit with cross-fitting on calibration tasks. External correctness models trained on the target's history match or beat self-assessment (GCM: no privileged self-knowledge; AUROC .85–.93). About 1k labels suffice for fine-tuned estimators, and cross-model estimation works (Kapoor 2024). Simple interpretable trajectory-feature calibrators work for agents (HTC, Zhang 2026). This directly answers the "rando model" objection. — [arXiv](https://arxiv.org/abs/2509.24988); [arXiv](https://arxiv.org/abs/2406.08391); [arXiv](https://arxiv.org/abs/2601.15778)
- **Optional, if logprobs are available: P(True)** of the judge's own verdict (Kadavath 2022). Note that token-probability aggregation across turns is fragile (Bouchard 2026). — [arXiv](https://arxiv.org/abs/2207.05221); [arXiv](https://arxiv.org/abs/2608.11552)
- **Guarantee procedure**: exact binomial (Clopper-Pearson) UCB plus fixed-sequence testing for P(wrong | accepted) ≤ α with probability ≥ 1−δ (Jung 2025 Theorem 1; LTT; RCPS). CRC (ICLR 2024) is the expectation-level alternative, valid only for monotone losses. — [arXiv](https://arxiv.org/abs/2407.18370); [arXiv](https://arxiv.org/abs/2110.01052); [arXiv](https://arxiv.org/abs/2101.02703); [arXiv](https://arxiv.org/abs/2208.02814)
- **Exchangeable unit = task**: conformal validity needs exchangeability, which fails for grouped observations unless handled hierarchically (Dunn et al., JASA; Lee et al. 2023). Splitting by task and using one trajectory per task (or task-level losses) is the standard fix. — [arXiv](https://arxiv.org/abs/1809.07441); [arXiv](https://arxiv.org/abs/2306.06342)
- **Budgets instead of invented costs**: AI-control audit budgets (Greenblatt 2024; Bhatt 2025) and matched-escalation-rate comparisons against random escalation (LEASH 2026). — [arXiv](https://arxiv.org/abs/2312.06942); [arXiv](https://arxiv.org/abs/2504.10374); [arXiv](https://arxiv.org/abs/2610.22280)
- **Uncertainty-type labels**: self-reported aleatoric/epistemic types are not validated, and the dichotomy is contested for agents (Kirchhof 2025; Mucsányi 2024; Liu 2023). Use measurable proxies such as input-clarification disagreement for ambiguity (Hou 2024). — [arXiv](https://arxiv.org/abs/2505.22655); [arXiv](https://arxiv.org/abs/2402.19460); [arXiv](https://arxiv.org/abs/2304.14399); [arXiv](https://arxiv.org/abs/2311.08718)

### Inferences
Concrete 3-day protocol (inferred from the above):
1. **Day 1: labels and signals.** Use the human-labeled trajectories (one verdict label per task). Compute signals 1–4 per trajectory (about 5–10 judge calls per trajectory) and log P(True) if the API exposes logprobs. Keep the existing 0.9·min + 0.1·mean score as one more candidate.
2. **Day 2: per-signal evaluation** on held-out tasks, over 500–1,000 random task-level 50/50 or 116/rest splits:
   - (a) ECE (15 equal-mass bins plus smooth ECE), Brier score, reliability diagram, before and after Platt/isotonic recalibration;
   - (b) AUROC for detecting wrong judge verdicts;
   - (c) the risk-coverage curve, with AURC and AUGRC;
   - (d) false-accept rate at fixed coverages (50%, 70%, 90%) and coverage at fixed false-accept rates (5%, 10%).
   - Include the trained combiner (cross-fitted) and two baselines: "no abstention" (always trust the judge) and random escalation at matched escalation rate.
3. **Day 3: guarantees and budgets.**
   - (a) For α ∈ {0.05, 0.10, 0.15} and δ = 0.05, pick the accept threshold by Clopper-Pearson + fixed-sequence.
   - (b) Report the mean and 90th percentile of realized test false-accept rate, coverage, and the fraction of splits violating α (target ≤ δ).
   - (c) Repeat with CRC on the false-accept loss 1{accepted ∧ wrong} and report its mean realized risk vs α.
   - (d) At human review budgets of 10%, 20% and 30% of runs, report the false-accept and false-reject rates of each signal.
   - (e) Show the 10:1:0.25 cost point only as one point, with a cost-ratio sensitivity plot.
   - (f) For the uncertainty-type labels, either drop them and report the 380/381 collapse as a negative result (consistent with Liu 2023 and Kirchhof 2025), or hand-label about 50 unsure items and report Cohen's κ.
4. **Report-writing checklist:**
   - state which risk is controlled (conditional false-accept rate vs joint);
   - state guarantee type (high-probability vs expectation);
   - state exchangeable unit (task);
   - state the smallest certifiable α given n (about 3/m with zero errors);
   - include the one-paragraph CRC derivation from Q6.

### Gaps
- No published protocol exactly matches "post-hoc LLM judge of recorded web-agent trajectories with a selective guarantee". The protocol above is assembled from judge (Jung 2025; Badshah 2026), agent-UQ (Bouchard 2026; Lin 2026; Zhang 2026) and conformal (Angelopoulos 2021–2024) sources.
- The numbers of judge calls (k, N, K) are taken from Trust or Escalate's settings, not tuned for trajectories.
- Venue confirmations still pending: Science (PPI), NeurIPS 2019 (Tibshirani), Annals of Statistics (Barber), ICML 2024 (Mohri & Hashimoto), TACL (Campos), NAACL 2024 (Geng), COLM 2025 (AgentRewardBench), and the journal versions of the Gentle Introduction and LTT. All of their arXiv IDs are verified.
