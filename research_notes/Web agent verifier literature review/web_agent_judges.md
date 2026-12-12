# Automatic evaluation and verification of web-agent and computer-use (GUI) agent trajectories: state of the art as of December 11, 2026

How these notes were verified (read before citing):
- **arXiv IDs, exact titles, first authors and dates** came from the arXiv export API, from arXiv abs/HTML pages fetched directly, or from the Semantic Scholar (S2) batch API, which returns the arXiv ID together with the title. Every arXiv ID below was returned by one of these sources. None was typed from memory without a check.
- **Venues** come from the arXiv "comments" or journal_ref field, from the official venue page (neurips.cc, icml.cc, iclr.cc, proceedings), or from the S2 `venue` field. A venue labelled "per S2" came only from the S2 `venue` field. That field is usually right, but cite the official page if the TA is strict.
- **First-author names** for some 2025-2026 papers appear only in S2 metadata, which hyphenates many given names (for example "Cheng-Guang Gan"). Where arXiv itself gave the name, I used the arXiv spelling. Otherwise I removed the hyphen (for example "Chaoqun Cui") and flagged the name if the spelling was ambiguous.
- **Model names in 2026 papers** (for example GPT-5.5, gpt-5.6-sol, Claude Sonnet 5, Qwen3.5) are quoted exactly as those papers report them.
- **Numbers marked "secondary"** came from a search-engine summary, not from the paper itself.
- **Some pages were read through a summarizing fetch tool.** These were the arXiv HTML of AgentRewardBench, Online-Mind2Web, Mind2Web 2, ABC, the Universal Verifier paper and the Certified Selective Automation paper. The numbers taken from them were reported back by that tool, so spot-check any number that ends up in a headline claim against the PDF.

## Key Question 1: What approaches exist for judging web/GUI agent trajectories, what inputs do they use, and how well do they perform?

### Takeaway
The field has moved through five families of trajectory judges, and each newer family mostly adds evidence-gathering rather than accuracy:
- holistic LLM/VLM judges (2024);
- key-point and rubric judges (2025), and rubric-first "universal verifiers" (2026);
- agentic judges that actively probe the environment (2025-2026);
- trained process/outcome reward models and critics (2025-2026);
- hybrid deterministic-plus-LLM checkers and self-verifying agents (late 2025-2026).

On expert-labeled web trajectories, the best off-the-shelf judges still sit around 70% precision on success (AgentRewardBench). Agreement with humans of about 85-87% (WebJudge) is the typical ceiling. The strongest 2026 rubric verifier only reaches the level of human-human agreement (Cohen's κ about 0.58-0.64), and it has no notion of confidence or abstention.

### Cited Findings

#### A. Holistic LLM/VLM judges (the "single judge" baselines)

- **"Autonomous Evaluation and Refinement of Digital Agents"** — Jiayi Pan et al., 2024, COLM 2024, arXiv:2404.06474 ([arXiv](https://arxiv.org/abs/2404.06474)).
  - **What it does:** proposes domain-general evaluators for web navigation and device control. Their outputs drive Reflexion-style inference-time refinement and filtered fine-tuning.
  - **Results:** the evaluators reach "between 74.4 and 92.9% agreement with oracle evaluation metrics". They improve WebArena state of the art by 29% and give about 75% relative improvement in device control ([arXiv](https://arxiv.org/abs/2404.06474)).
  - **Variants:** AgentRewardBench re-implements it as AER-V (a VLM on the screenshot) and AER-C (a caption of the final state), both on GPT-4o ([AgentRewardBench HTML](https://arxiv.org/html/2504.08942v2)).
  - **Weaknesses:** on Online-Mind2Web it reaches 79.4% human agreement with GPT-4o. It is criticized for considering only the final screenshot, so agreement drops on long trajectories ([Online-Mind2Web HTML](https://arxiv.org/html/2504.01382v4)).
  - **For the team:** this is the canonical "single LLM judge" baseline that any verifier must beat on AgentRewardBench.

- **"WebVoyager: Building an End-to-End Web Agent with Large Multimodal Models"** — Hongliang He et al., 2024, ACL 2024 (main), arXiv:2401.13919 ([arXiv](https://arxiv.org/abs/2401.13919)).
  - **What it does:** introduces a GPT-4V automatic evaluation protocol for open-ended web tasks, which reads screenshots plus the agent's final answer.
  - **Results:** the protocol "achieves 85.3% agreement with human judgment". The agent itself reaches 59.1% success ([arXiv](https://arxiv.org/abs/2401.13919)).
  - **Later re-measurement, Online-Mind2Web:** only 73.9% agreement with GPT-4o and 78.7% with o4-mini. Hallucinated final responses "frequently lead to a high false positive rate" ([Online-Mind2Web HTML](https://arxiv.org/html/2504.01382v4)).
  - **Later re-measurement, Universal Verifier paper:** the WebVoyager judge with GPT-4o has a false-positive rate of 0.45 on its Internal set and 0.60 on its Browserbase set ([UV HTML](https://arxiv.org/html/2604.06240)).
  - **For the team:** this is the textbook example of a judge that trusts the agent's own answer.

- **"Scaling Agents for Computer Use"** (Behavior Judge, BJudge) — Gonzalo Gonzalez-Pumariega et al., 2025; v2 revised 2026-02-03. TMLR per S2. arXiv:2510.02250 ([arXiv](https://arxiv.org/abs/2510.02250); [S2 venue](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2510.02250?fields=venue,year)).
  - **What it does:** turns each rollout into a "behavior narrative" and has a judge compare candidate rollouts to select one (best-of-N).
  - **Results:** OSWorld 72.6%, against a human level of 72.36%. It generalizes to WindowsAgentArena and AndroidWorld ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2510.02250?fields=title,abstract)).
  - **For the team:** comparative and narrative judging works well for *selection*. Compressing a trajectory into a narrative is a cheap pre-processing step the team could borrow. The current arXiv title is the one given here; the v1 title differed (not re-checked).

- **"InSTA: Towards Internet-Scale Training For Agents"** — Brandon Trabucco et al., 2025, arXiv:2502.06776; venue not confirmed ([arXiv](https://arxiv.org/abs/2502.06776)).
  - **Results:** an LLM judge filters synthetic web trajectories. It judges successful trajectories "with an accuracy of 82.6%" and identifies harmful content with 97% accuracy ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2502.06776?fields=title,abstract)).
  - **For the team:** about 80% judge accuracy is typical even in data-curation pipelines.

- **"Reinforcement Learning for Computer-Use Agents with Autonomous Evaluation"** — Marta Sumyk et al., 2026, GLOW workshop at IJCAI 2026, arXiv:2606.24515 (arXiv comment).
  - **What it does:** a VLM judges completion from the *final screenshot plus the instruction*. Its feedback is modelled as a noisy binary channel, and a noise-corrected reward estimator is used for PPO.
  - **Results:** an average of +12.6 points over zero-shot and +5.1 points over raw evaluator rewards on macOSWorld, Windows Agent Arena and OSWorld ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2606.24515?fields=title,abstract)).
  - **For the team:** a judge's *measured* false-positive and false-negative rates are directly useful downstream. That is an argument for reporting calibrated error rates, not just accuracy.

#### B. Key-point, rubric and rubric-tree judges (closest to the team's checklist design)

- **WebJudge in "An Illusion of Progress? Assessing the Current State of Web Agents"** — Tianci Xue et al., 2025, COLM 2025 (arXiv journal_ref), arXiv:2504.01382 ([arXiv](https://arxiv.org/abs/2504.01382)).
  - **How WebJudge works:** it runs in three steps: (1) LLM key-point identification from the task; (2) per-screenshot relevance scoring, keeping screenshots scored at least 3 on a 1-5 scale; (3) an outcome judgment over the task, key points, key screenshots and action history. It deliberately does *not* rely on the agent's final response ([HTML](https://arxiv.org/html/2504.01382v4)).
  - **Agreement with humans:** 83.6% with GPT-4o, 85.7% with o4-mini, and 87.0% for the fine-tuned WebJudge-7B. Baselines: AER 79.4%, AgentTrek 66.9%, WebVoyager 73.9% ([HTML](https://arxiv.org/html/2504.01382v4)).
  - **Later re-measurement:** the 2026 Universal Verifier study found WebJudge (o4-mini) still had false-positive rates of 0.22 (Internal) and 0.40 (Browserbase), with κ of 0.44 and 0.26 ([UV HTML](https://arxiv.org/html/2604.06240)).
  - **For the team:** a WebJudge key point is essentially the team's "required" checklist item. WebJudge's modest gain over holistic judges matches the team's "barely better than a single judge" result.

- **"Mind2Web 2: Evaluating Agentic Search with Agent-as-a-Judge"** — Boyu Gou et al., 2025, NeurIPS 2025 per S2, arXiv:2506.21506 ([arXiv](https://arxiv.org/abs/2506.21506); [S2 venue](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2506.21506?fields=venue,year)).
  - **What it does:** builds task-specific judge agents around tree-structured rubrics. Leaves are binary. "Critical" nodes gate their parent, while non-critical nodes give partial credit. Trees average about 50 nodes (maximum 603) and about 4 levels deep.
  - **How judging works:** an Extractor and a URL-based Verifier (o4-mini) check each claim against the cited page text and screenshots ([HTML](https://arxiv.org/html/2506.21506v2)).
  - **Reliability:** judge correctness of 99.03% after excluding human-evaluator mistakes. There were 35 discrepancies out of 720 leaf verifications; 27 were human errors and 7 were true judge errors ([HTML](https://arxiv.org/html/2506.21506v2)).
  - **Scope:** the benchmark has 130 tasks built with over 1,000 hours of human labor ([arXiv](https://arxiv.org/abs/2506.21506)). It verifies *answers to agentic-search tasks* against sources, not state-changing actions or side effects.
  - **For the team:** critical-node gating is a published precedent for "required" items. The near-perfect reliability depends on having verifiable cited URLs, which web-action trajectories do not provide.

- **"The Art of Building Verifiers for Computer Use Agents"** (Universal Verifier, UV) — Corby Rosset et al., 2026 (v1 April 5, 2026), arXiv:2604.06240, Microsoft Research ([arXiv](https://arxiv.org/abs/2604.06240)).
  - **Design:**
    - Rubrics are generated *from the task alone, before seeing the trajectory*, to avoid confirmation bias.
    - Criteria do not overlap.
    - There is a separate process score (0-1) and a binary outcome score.
    - Uncontrollable failures (CAPTCHA, out-of-stock items) are not penalized; controllable ones are.
    - A screenshot × criterion relevance matrix selects the top-k screenshots per criterion.
    - A separate pass detects unsolicited side effects, which only partially penalize the process score ([HTML](https://arxiv.org/html/2604.06240)).
  - **Results against humans (GPT-5.2 backbone, outcome label):**

    | Split | Accuracy | κ | FNR | FPR |
    |---|---|---|---|---|
    | Internal | 0.81 | 0.64 | 0.32 | 0.01 |
    | Browserbase | 0.88 | 0.58 | 0.31 | 0.08 |

    Human-human outcome κ on Browserbase was only 0.53-0.57 ([HTML](https://arxiv.org/html/2604.06240)).
  - **Effect of showing annotators the verifier's verdict:** 16.6% of outcome judgments changed, and 31 of 34 flips went from success to failure ([HTML](https://arxiv.org/html/2604.06240)).
  - **No uncertainty handling:** the paper reports "no confidence scores or abstention mechanism" ([HTML](https://arxiv.org/html/2604.06240)).
  - **For the team:** this is the closest published analogue to the team's checklist-plus-side-effect design, so it must be cited and compared. Its lack of a confidence or abstention layer is precisely the space the team's thresholds occupy.

- **"Task-Adaptive Rubrics for GUI Reward Modeling"** (AdaptRubric) — Tao Xiong et al., 2026, arXiv:2608.24174 ([arXiv](https://arxiv.org/abs/2608.24174)).
  - **Problem it targets:** existing GUI outcome verifiers' criteria "can transfer checks across tasks, overlook concrete constraints in the current instruction, or become overly strict by enforcing unstated requirements".
  - **Method and results:** coarse-to-fine rubrics, first retrieved per task family and then generated per instance. Reported gains are +3.6 F1 over the baseline average and +4.23 task success in online RL ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2608.24174?fields=title,abstract)).
  - **For the team:** an LLM-written checklist is known to over-generate requirements ("phantom criteria", in the UV paper's terms). Over-strict checklists may explain part of the team's false negatives.

#### C. Agent-as-a-Judge (judges that act: browse, call tools, probe state)

- **"Agent-as-a-Judge: Evaluate Agents with Agents"** — Mingchen Zhuge et al., 2024, ICML 2025 per S2, arXiv:2410.10934 ([arXiv](https://arxiv.org/abs/2410.10934); [S2 venue](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2410.10934?fields=venue,year)).
  - **What it does:** an agentic judge that gives intermediate feedback over the whole task-solving process. It is tested on DevAI, which has 55 AI-development tasks and 365 hierarchical requirements.
  - **Results:** it "dramatically outperforms LLM-as-a-Judge and is as reliable as our human evaluation baseline" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2410.10934?fields=title,abstract)).
  - **Scope caveat:** the domain is code generation, not web or GUI. Cite it as the origin of the paradigm.

- **"AJ-Bench: Benchmarking Agent-as-a-Judge for Environment-Aware Evaluation"** — Wentao Shi et al., 2026, ACL 2026 per S2, arXiv:2604.18240 ([arXiv](https://arxiv.org/abs/2604.18240)).
  - **Scope:** 155 tasks and 516 annotated trajectories across search, data systems and GUI domains. It tests information acquisition, state verification and process verification.
  - **Results:** agent judges show "consistent performance gains over LLM-as-a-Judge baselines" but leave "substantial open challenges" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2604.18240?fields=title,abstract)).

- **"Agentic Reward Modeling: Verifying GUI Agent via Progressive Trajectory-Grounded Interaction"** (VAGEN) — Chaoqun Cui et al., 2026 (posted January 31, 2026), arXiv:2602.00575 ([arXiv](https://arxiv.org/abs/2602.00575)).
  - **Motivation:** passive LLM judges are "constrained by partial state observability, since key evidence often resides in latent environment states beyond the trajectory".
  - **Method and results:** a tool-augmented verifier agent probes the environment progressively ("surface-to-latent, cheap-to-expensive"). It improves evaluation accuracy on OSWorld-Verified and AndroidWorld; the abstract gives no numbers ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2602.00575?fields=title,abstract)).
  - **For the team:** recorded trajectories *cannot* be probed, so offline judges hit an observability ceiling. That is a principled reason for an "escalate" outcome.

- **"GUI-PRA: Process Reward Agent for GUI Tasks"** — Tao Xiong et al., 2025, arXiv:2509.23263 ([arXiv](https://arxiv.org/abs/2509.23263)).
  - **Method:** a training-free process-reward *agent* that synthesizes state-specific criteria and actively inspects UI evidence with visual tools.
  - **Results:** +5.0% on AndroidWorld and +6.5% on Mobile-MiniWoB++ over standard PRMs, with 54.74% AndroidWorld success using Qwen3-VL ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2509.23263?fields=title,abstract)).

- **"SeekJudge: A Practical Reward Framework for Reinforcement Learning in Computer-Use Agents"** — Yang Wan et al., 2026, arXiv:2607.23263 ([arXiv](https://arxiv.org/abs/2607.23263)).
  - **Method:** four agents (Condense, Ground, Seek, Analyze) run a Seek-Analyze loop over the trajectory. A seed-driven distillation pipeline expands a few human-labeled seed trajectories into about 10K densely labeled ones. The paper also introduces CUAStepBench.
  - **Claims:**
    - It is "the first model-based reward to match or surpass native rule-based reward in online RL".
    - **SeekJudge-9B exceeds rule-based evaluation by 9.5 F1 on AgentRewardBench** ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2607.23263?fields=title,abstract)).
    - A secondary search summary says CUAStepBench covers 278 tasks over 177 applications. UNVERIFIED in the primary source.
  - **For the team:** this is a 2026 AgentRewardBench number the team must compare against.

- **Surveys:**
  - "When AIs Judge AIs: The Rise of Agent-as-a-Judge Evaluation for LLMs" — Fangyi Yu, 2025, arXiv:2508.02994 ([arXiv](https://arxiv.org/abs/2508.02994)).
  - "Agent-as-a-Judge" (survey) — Runyang You et al., 2026, arXiv:2601.05111. This ID was returned by S2 when I queried a *different* ID (2611.18067) that a search engine had listed under the same title, so the ID mapping is UNVERIFIED ([S2 record](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2601.05111?fields=title,year)).
  - "Survey on Evaluation of LLM-based Agents" — Asaf Yehudai et al., 2025, ACL Findings (arXiv comment), arXiv:2503.16416 ([arXiv](https://arxiv.org/abs/2503.16416)).

#### D. Checklist PRMs, trained critics and reward models

- **"Web-Shepherd: Advancing PRMs for Reinforcing Web Agents"** — Hyungjoo Chae et al., 2025, NeurIPS 2025 Spotlight (arXiv comment), arXiv:2505.15277 ([arXiv](https://arxiv.org/abs/2505.15277)).
  - **What it does:** the first step-level process reward model for web navigation. It is trained on the WebPRM Collection, which has 40K step-level preference pairs *with annotated checklists*. It also introduces WebRewardBench, a meta-evaluation benchmark for PRMs.
  - **Results:**
    - About 30 points better accuracy than GPT-4o on WebRewardBench.
    - Used as the verifier for a GPT-4o-mini policy on WebArena-lite, it gives +10.9 points at 10× less cost than using GPT-4o-mini as the verifier ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2505.15277?fields=title,abstract)).
  - **For the team:** this is the direct precedent for "LLM-generated checklist, then per-item scoring". Novelty cannot rest on the checklist itself.

- **"From Trajectories to Grounded Preferences: Process Preference Synthesis via Interaction Element Graphs for Web PRMs"** (SURFPRM) — Yangzhe Peng et al., 2026, arXiv:2609.32351 ([arXiv](https://arxiv.org/abs/2609.32351)).
  - **Finding:** existing comparative web PRM data (WebArbiter) contains only 24.19% "grounded minimal contrastive pairs", so PRMs learn shortcuts.
  - **Results:** graph-guided negatives raise that share to 74.60%. Reward-guided search on WebArena-Lite then improves GPT-4o by 14.21% and GPT-4o-mini by 12.83% ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2609.32351?fields=title,abstract)).

- **"Look Before You Leap: A GUI-Critic-R1 Model for Pre-Operative Error Diagnosis in GUI Automation"** — Yuyang Wanyan et al., 2025, NeurIPS 2025 per S2, arXiv:2506.04614 ([arXiv](https://arxiv.org/abs/2506.04614); [S2 venue](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2506.04614?fields=venue,year)).
  - **What it does:** a *pre-operative* critic that judges an action before it executes, motivated by irreversible outcomes like deletions or payments. It is trained with Suggestion-aware GRPO and ships with the GUI-Critic-Train and GUI-Critic-Test datasets.
  - **Results:** better critic accuracy than current MLLMs on mobile and web, and better success and efficiency online; the abstract gives no numbers ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2506.04614?fields=title,abstract)).
  - **For the team:** a step-level, pre-action critic is a different problem from post-hoc trajectory verification. Cite it to delineate scope.

- **"Beyond Binary: Reframing GUI Critique as Continuous Semantic Alignment"** (BBCritic) — Yuchen Sun et al., 2026, AAAI 2027 (arXiv comment), arXiv:2605.14311 ([arXiv](https://arxiv.org/abs/2605.14311)).
  - **Finding:** binary GUI critics make valid and plausible-but-invalid actions indistinguishable.
  - **Results:** a contrastive "affordance space" critic (BBCritic-3B) outperforms 7B binary state-of-the-art critics, and the paper introduces BBBench ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2605.14311?fields=title,abstract)).

- **"UI-Genie: A Self-Improving Approach for Iteratively Boosting MLLM-based Mobile GUI Agents"** — Han Xiao et al., 2025, NeurIPS 2025 per S2, arXiv:2505.21496 ([arXiv](https://arxiv.org/abs/2505.21496); [S2 venue](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2505.21496?fields=venue,year)).
  - **Reward model:** UI-Genie-RM uses an image-text interleaved architecture and unifies action-level and task-level rewards.
  - **Training data:** generated by rule-based verification, *controlled trajectory corruption* and hard-negative mining. The resulting datasets are UI-Genie-RM-517k and UI-Genie-Agent-16k, and the agent reaches state of the art over three self-improvement generations ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2505.21496?fields=title,abstract)).
  - **For the team:** controlled corruption is a cheap way to create labelled negatives, for example injected side effects, to stress-test a verifier.

- **"ZeroGUI: Automating Online GUI Learning at Zero Human Cost"** — Chenyu Yang et al., 2025, arXiv:2505.23762; venue not confirmed (S2 lists arXiv only) ([arXiv](https://arxiv.org/abs/2505.23762)).
  - **Method:** VLM-based task generation plus *VLM-based reward estimation "without hand-crafted evaluation functions"*, plus two-stage online RL.
  - **Results:** improves UI-TARS and Aguvis on OSWorld and AndroidLab; the abstract gives no numbers ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2505.23762?fields=title,abstract)).
  - **For the team:** this is the "VLM as reward estimator" pattern. Its errors flow straight into RL, which is why judge calibration matters.

- **Earlier VLM-evaluator-as-reward systems:**
  - "DigiRL: Training In-The-Wild Device-Control Agents with Autonomous Reinforcement Learning" — Hao Bai et al., 2024, NeurIPS 2024 per S2, arXiv:2406.11896. An Android RL environment "equipped with a VLM-based evaluator", improving from 17.7 to 67.2% on AitW ([arXiv](https://arxiv.org/abs/2406.11896)).
  - "Proposer-Agent-Evaluator (PAE): Autonomous Skill Discovery For Foundation Model Internet Agents" — Yifei Zhou et al., 2024, ICML 2025 per S2, arXiv:2412.13194. An "autonomous VLM-based success evaluator" provides the RL reward ([arXiv](https://arxiv.org/abs/2412.13194)).
  - "OS-Genesis: Automating GUI Agent Trajectory Construction via Reverse Task Synthesis" — Qiushi Sun et al., 2024, ACL 2025 (arXiv comment), arXiv:2412.19723. A trajectory reward model filters synthesized trajectories ([arXiv](https://arxiv.org/abs/2412.19723)).
  - "WebRL: Training LLM Web Agents via Self-Evolving Online Curriculum Reinforcement Learning" — Zehan Qi et al., 2024, ICLR 2025 (arXiv comment), arXiv:2411.02337 ([arXiv](https://arxiv.org/abs/2411.02337)). Its use of an outcome-supervised reward model is from memory: UNVERIFIED.

- **GUI process-reward line, 2025:**
  - "ProgRM: Build Better GUI Agents with Progress Rewards" — Danyang Zhang et al., 2025, arXiv:2505.18121. A per-step progress predictor with LCS-based self-annotation ([arXiv](https://arxiv.org/abs/2505.18121)).
  - "GUI-Shepherd: Reliable Process Reward and Verification for Long-Sequence GUI Tasks" — Cong Chen et al., 2025, arXiv:2509.23738. Trained on 52k interactions with human scores. It adds +7.7 points on AndroidWorld through online PPO and +5.1 when used as an inference verifier ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2509.23738?fields=title,abstract)).
  - "Guiding VLM Agents with Process Rewards at Inference Time for GUI Navigation" — Zhiyuan Hu et al., 2025, arXiv:2504.16073. +3.4% single-step accuracy, and about 33% higher task success in one dynamic environment ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2504.16073?fields=title,abstract)).

- **GUI process-reward line, 2026:**
  - "Adaptive Milestone Reward for GUI Agents" (ADMIRE) — Congmin Zheng et al., 2026, arXiv:2602.11524. Notes that process rewards are "prone to bias and reward hacking", and reports more than 10% absolute gain on AndroidWorld ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2602.11524?fields=title,abstract)).
  - "Adaptive-Group Process Rewards for GUI Agents" — Zirui Shang et al., 2026, arXiv:2610.17710 ([arXiv](https://arxiv.org/abs/2610.17710)).
  - "VisCritic: Visual State Comparison as Process Reward for GUI Agents" — Jiachen Qian, 2026, ECCV 2026 (journal_ref LNCS vol 17026), arXiv:2606.24525. A Siamese ViT compares pre- and post-action screenshots ([arXiv](https://arxiv.org/abs/2606.24525)).
  - "StainFlow: Entity-Stain Tracking and Evidence Linking for Process Rewards in GUI Agents" — Haojie Hao et al., 2026, arXiv:2606.07027. +3.2% online-RL success and +1.8% completion-judgment accuracy, both relative ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2606.07027?fields=title,abstract)).

- **"Automated Trajectory Evaluation for Mobile Agents via Step-Level Consequence Reasoning and Aggregation"** (CRATE / CRATE-S) — Pengshuai Yang et al., 2026, arXiv:2608.20797 ([arXiv](https://arxiv.org/abs/2608.20797)).
  - **Method:** a two-stage VLM judge that extracts *action-conditioned state changes per step*, then aggregates them. CRATE-S extends this to operational safety.
  - **Results:** CRATE reaches F1 0.833 on AndroidWorld, beating SPA-Bench by 20%. CRATE-S reaches F1 0.697 on MobileRisk ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2608.20797?fields=title,abstract)).
  - **For the team:** this is the nearest 2026 analogue to a two-axis outcome + safety judge. Its safety F1 of about 0.70 is a realistic ceiling to cite for a side-effect axis.

- **"Right Screen, Wrong Transition: World Models as Verifiers for GUI Agents"** (LGWM) — Jiaming Zhang et al., 2026, arXiv:2610.11942 ([arXiv](https://arxiv.org/abs/2610.11942)).
  - **Method:** a decoder-free world model trained on 1.85M GUI transitions predicts the *representation* of the next screen. Verification then becomes a vector comparison.
  - **Results:**
    - 0.987 AUC at 17 ms per decision on RSWT-Bench.
    - 0.953 AUC at separating harmful from benign violations, "where prompted VLMs are near chance" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2610.11942?fields=title,abstract)).

- **General-agent reward modelling** (not GUI-specific; only titles and venues were checked):
  - "AgentRM: Enhancing Agent Generalization with Reward Modeling" — Yu Xia et al., 2025, ACL 2025 Main (arXiv comment), arXiv:2502.18407 ([arXiv](https://arxiv.org/abs/2502.18407)).
  - "Process Reward Models for LLM Agents: Practical Framework and Directions" — Sanjiban Choudhury, 2025, arXiv:2502.10325 ([arXiv](https://arxiv.org/abs/2502.10325)).
  - "Reinforcement Learning in GUI Agents: A Survey Toward Digital Inhabitants" — Junan Hu et al., 2026, TMLR (journal_ref), arXiv:2604.27955. Observes that "the tension between reliability and scalability is motivating the adoption of composite, multi-tier reward architectures" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2604.27955?fields=title,abstract)).

#### E. Hybrid deterministic + LLM checking, state- and event-based checking

- **"OS-Sentinel: Towards Safety-Enhanced Mobile GUI Agents via Hybrid Validation in Realistic Workflows"** — Qiushi Sun et al., 2025 (arXiv October 2025), ACL per S2 (year not confirmed), arXiv:2510.24411 ([arXiv](https://arxiv.org/abs/2510.24411)).
  - **Method:** combines a *formal verifier* for explicit system-level violations with a *VLM contextual judge* for contextual risk. It introduces MobileRisk-Live.
  - **Results:** 10%-30% improvements over existing approaches ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2510.24411?fields=title,abstract)).
  - **For the team:** this is the published precedent for "trace rules + LLM judge" on a safety axis.

- **"VeriSafe Agent: Safeguarding Mobile GUI Agent via Logic-based Action Verification"** — Jungjae Lee et al., 2025, MobiCom per S2, arXiv:2503.18492. It autoformalizes instructions into specifications and verifies actions at runtime, with 94.33%-98.33% accuracy on 300 instructions across 18 apps ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2503.18492?fields=title,abstract)).

- **"ShieldAgent: Shielding Agents via Verifiable Safety Policy Reasoning"** — Zhaorun Chen et al., 2025, ICML 2025 per S2, arXiv:2503.22738.
  - **Method:** a guardrail agent that checks action trajectories against probabilistic rule circuits.
  - **Results:** ShieldAgent-Bench (3K pairs, 6 web environments), +11.3% over prior methods, and 90.1% recall ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2503.22738?fields=title,abstract)).

- **"WebPageBench: Event-Level Verification and Controlled UI-Variant Generation for Web Agents"** — Anton Emelyanov et al., 2026, arXiv:2609.35026 ([arXiv](https://arxiv.org/abs/2609.35026)).
  - **Method:** success comes from typed event logs emitted by instrumented mock sites, "with no judge model". The release has 152 tasks.
  - **Result:** the gap between what agents *declare* finished and what the log confirms "reaches 41 points". One configuration declares every task finished but satisfies only 59% ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2609.35026?fields=title,abstract)).

- **"Screenshots Are Not State: Transactional Verification and Compilation for GUI Agents"** (CommitJIT) — Richard Abrich, 2026, arXiv:2611.39728 ([arXiv](https://arxiv.org/abs/2611.39728)).
  - **Finding:** "a vision-language critic before every step backfires: per-step false positives compound with horizon length, and one screenshot cannot see off-screen tabs, closed folders, or writes that no view shows".
  - **Method:** checks only at state-changing boundaries, using deterministic checks, read-back and a "calibrated local 4B visual verifier".
  - **Results:** Silent Error Rate falls from 95.5% to 27.3% on ST-WebAgentBench (N=44) and from 35.0% to 5.0% on OS-Harm (N=20). It abstains on 12/12 of a clinical-judgment suite ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2611.39728?fields=title,abstract)).
  - **Caveat:** this is a single-author preprint with small samples.

- **"Task-State Governance: A Virtual Machine for Verifiable and Recoverable GUI Agent Execution"** (TaskVM) — Wenkui Yang et al., 2026, arXiv:2610.20100. It verifies outcomes "through independent observation" and marks each action as reversible, compensatable or irreversible ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2610.20100?fields=title,abstract)).

- **"WebCanvas: Benchmarking Web Agents in Online Environments"** — Yichen Pan et al., 2024, arXiv:2406.12373 ([arXiv](https://arxiv.org/abs/2406.12373)). Its "key-node" intermediate-state evaluation is described from memory: UNVERIFIED.

#### F. Self-verification and reflection

- **"Reflexion: Language Agents with Verbal Reinforcement Learning"** — Noah Shinn et al., 2023, arXiv:2303.11366; venue not checked here ([arXiv](https://arxiv.org/abs/2303.11366)). This is the foundational self-reflection loop. Pan et al. 2024 used external evaluators to drive Reflexion on WebArena ([arXiv](https://arxiv.org/abs/2404.06474)).

- **Search-based agents with self-critique or value functions** (title and venue checked only):
  - "Agent Q: Advanced Reasoning and Learning for Autonomous AI Agents" — Pranav Putta et al., 2024, arXiv:2408.07199 ([arXiv](https://arxiv.org/abs/2408.07199)).
  - "Tree Search for Language Model Agents" — Jing Yu Koh et al., 2024, TMLR per S2, arXiv:2407.01476 ([arXiv](https://arxiv.org/abs/2407.01476)).
  - The descriptions of their self-critique and value-function components are from memory: UNVERIFIED.

- **"GUI-Reflection: Empowering Multimodal GUI Models with Self-Reflection Behavior"** — Penghao Wu et al., 2025, NeurIPS 2025 per S2, arXiv:2506.08012. It adds self-reflection and error-correction stages (pre-training, SFT, online reflection tuning) using automatically generated reflection data ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2506.08012?fields=title,abstract)).

- **"SmartSnap: Proactive Evidence Seeking for Self-Verifying Agents"** — Shaofei Cai et al., 2025 (v2 January 2026), arXiv:2512.22322 ([arXiv](https://arxiv.org/abs/2512.22322)).
  - **Method:** instead of passive post-hoc verification, the agent must "prove its accomplishment with curated snapshot evidences" following its 3C principles (Completeness, Conciseness, Creativity). Those snapshots are the *sole* input to an LLM judge.
  - **Results:** gains of up to 26.08% for an 8B model and 16.66% for a 30B model on mobile tasks ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2512.22322?fields=title,abstract)).
  - **For the team:** evidence sufficiency is a natural "unsure" trigger. If the needed evidence was never captured, escalate.

- **"CLIFT: Conformal Self-Verification for Web Agent Training and Test-Time Scaling"** — Yifan Zhang et al., 2026, NeurIPS 2026 poster ([NeurIPS page](https://neurips.cc/virtual/2026/poster/150357)), arXiv:2610.06829 ([arXiv](https://arxiv.org/abs/2610.06829)).
  - **Method:**
    - The agent answers natural-language verification questions about its own rollouts.
    - A "Compositional Conformal Certifier" keeps only question signals that agree with a training-time judge.
    - At test time, "Conformal Trajectory Selection" uses a conservative majority vote to decide whether to swap away from the incumbent rollout, with no external judge.
  - **Results:** state of the art among open-source agents on WebArena Infinity, and transfer to GPT-5.5 on VisualWebArena ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2610.06829?fields=title,abstract)). Slides report 61.8%→72.6% (secondary).
  - **For the team:** conformal ideas are now used to *filter verification signals*. This is related to, but not the same as, risk-controlled escalation to humans.

### Inferences
- The team's pipeline combines four ingredients, and each one has a published 2025-2026 precedent:
  - LLM checklist → required, prohibited and incidental items: Web-Shepherd checklists, WebJudge key points, Mind2Web 2 critical-node rubric trees, UV rubrics and AdaptRubric.
  - Per-item LLM scoring.
  - Deterministic trace rules: OS-Sentinel, CommitJIT, WebPageBench, and the structured auditor in the self-report-leakage paper.
  - Two axes, outcome and side effect: UV's separate side-effect pass, CRATE/CRATE-S and OS-Harm.

  The pipeline is therefore no longer novel as an architecture. Its distinctive part is the uncertainty-typing and risk-controlled triage layer.
- "Barely better than a single judge" is the *expected* result in 2026 literature:
  - MobileJudgeBench found a simple sampled-screenshot judge "competitive with, and often exceeds, purpose-built methods". The backbone LLM, not the pipeline, is the primary driver (KQ2).
  - WebJudge improved over WebVoyager's judge by only single-digit points.
  - The team should frame this as a replication of a known ceiling, not as a failure.
- Active evidence gathering (VAGEN, GUI-PRA, SeekJudge, Agent-as-a-Judge) and environment-grounded checks (WebArena Verified backend state, WebPageBench event logs) are where accuracy gains are coming from. A judge restricted to *recorded* trajectories, like the team's, cannot use them. This structural observability limit justifies abstention or escalation instead of more accuracy engineering.

### Gaps
- I did not retrieve per-benchmark numbers for ZeroGUI, GUI-Critic-R1, UI-Genie-RM, ProgRM, VAGEN or Adaptive-Group PR; their abstracts state gains without numbers.
- The NNetNav judge used in AgentRewardBench ("Murty et al., 2025") was not independently verified (no arXiv ID collected).
- I could not confirm OpenAI, Anthropic or Google CUA grader designs from primary sources. None are cited here.

## Key Question 2: What do meta-evaluation benchmarks (benchmarks of the judges) show?

### Takeaway
Every judge-meta-benchmark from 2025-2026 tells the same story:
- Off-the-shelf judges reach roughly 70% precision on web success (AgentRewardBench) and about 85-87% raw agreement (Online-Mind2Web).
- Rubric verifiers reach human-level κ but not human-level reliability (CUAVerifierBench).
- Side-effect and safety judgments are much weaker than success judgments: AgentRewardBench side-effect F1 is 14-20, and safety judges score F1 about 0.70-0.79.
- The LLM backbone matters more than the judging recipe (MobileJudgeBench).
- Judge accuracy has a task-difficulty ceiling, at 77-82% on hard tool-calling queries (AgentJudgeBench).

### Cited Findings

#### AgentRewardBench (the team's dataset)

**"AgentRewardBench: Evaluating Automatic Evaluations of Web Agent Trajectories"** — Xing Han Lù et al., 2025, arXiv:2504.08942 (v2 October 6, 2025) ([arXiv](https://arxiv.org/abs/2504.08942)). COLM 2025 according to the OSU NLP GUI-Agents paper list ([OSU list](https://osu-nlp-group.github.io/GUI-Agents-Paper-List/papers/arxiv-2504-08942)); the arXiv page and S2 show no venue, so cite as "COLM 2025" only after checking the COLM proceedings.

- **Dataset composition:**
  - 1,302 trajectories, 4 agents (Claude 3.7 Sonnet, GPT-4o, Llama 3.3 70B, Qwen2.5-VL) and 5 benchmarks (WebArena, VisualWebArena, AssistantBench, WorkArena, WorkArena++).
  - 351 unique tasks; a 196 dev / 1,106 test split; 3,906 binary annotations.
  - 6 expert annotators, with inter-annotator agreement on success of 89.3% ([HTML](https://arxiv.org/html/2504.08942v2)).
- **Judges compared:** 12 LLM judges:
  - AER-V and AER-C (Pan et al., on GPT-4o);
  - the NNetNav judge (Llama 3.3 70B, using summaries of observation changes);
  - the paper's "simplified judge" with accessibility-tree input (Claude 3.7 Sonnet, GPT-4o, GPT-4o-mini, Llama 3.3, Qwen2.5-VL) or screenshot input (Claude 3.7 Sonnet, GPT-4o, GPT-4o-mini, Qwen2.5-VL).

  The simplified judge also sees the agent's reasoning and actions ([HTML](https://arxiv.org/html/2504.08942v2)).
- **Best judge on success:** GPT-4o with accessibility-tree input, precision 69.8, recall 83.1, F1 75.9. "No judge exceeds 70% precision" ([HTML](https://arxiv.org/html/2504.08942v2)).
- **Best success precision per benchmark:**

  | Benchmark | Best judge | Precision | Recall |
  |---|---|---|---|
  | AssistantBench | Claude 3.7 (A) | 87.5 | – |
  | VisualWebArena | Claude 3.7 (S) | 64.8 | – |
  | WebArena | GPT-4o (A) | 70.2 | 89.1 |
  | WorkArena | GPT-4o (A) | 94.6 | – |
  | WorkArena++ | three-way tie | 66.7 | – |

  No single judge leads everywhere ([HTML](https://arxiv.org/html/2504.08942v2)).
- **Rule-based evaluators:**
  - Official rule-based evaluation scores precision 83.8, recall 55.9, F1 67.1. Rule-based evaluation "underreports" success.
  - For GPT-4o on WebArena: experts give 42.3%, the GPT-4o judge 50.0%, and rule-based evaluation 25.6% (16.7 points below the experts) ([HTML](https://arxiv.org/html/2504.08942v2)).
- **Side effects and looping:**
  - Both are annotated and scored only for judges that predict them; AER and NNetNav do not.
  - **Side effects are poorly predicted:** GPT-4o (A) precision 7.7, recall 91.7, F1 14.2; Claude 3.7 (A) 14.0 / 34.7 / 20.0.
  - **Repetition (looping) is predicted well:** GPT-4o (A) 80.4 / 96.9 / 87.9; Claude 3.7 (A) 82.8 / 94.9 / 88.4 ([HTML](https://arxiv.org/html/2504.08942v2)).
  - Low side-effect precision probably reflects a low base rate of positive side-effect labels. That is my inference; base rates were not extracted.
- **Inputs:** an ablation found that screenshot-only input gave higher precision for success and repetition than providing both inputs ([HTML](https://arxiv.org/html/2504.08942v2)).
- **For the team:**
  - The success axis is crowded; it is the axis that SeekJudge and the Certified Selective Automation paper target in 2026 (KQ4, KQ5).
  - The **side-effect axis is where judges are weakest and where almost no follow-up work exists**.

#### Online-Mind2Web and WebJudge

**"An Illusion of Progress? Assessing the Current State of Web Agents"** — Tianci Xue et al., 2025, COLM 2025, arXiv:2504.01382 ([arXiv](https://arxiv.org/abs/2504.01382)).

- **Benchmark:** 300 tasks over 136 live websites ([arXiv](https://arxiv.org/abs/2504.01382)).
- **Judge agreement:** WebJudge agrees with humans about 85% of the time (exact figures under KQ1).
- **Inflation of earlier results:**
  - A simple search agent scored 51% on WebVoyager tasks but only 22% on Online-Mind2Web.
  - Human-evaluated success was 61.3% for Operator and 56.3% for Claude Computer Use 3.7; most other agents were around 30%.
  - Browser Use's reported results relied on WebVoyager's auto-evaluator ([HTML](https://arxiv.org/html/2504.01382v4)).
- **For the team:** this is the source for the claim that lenient auto-judges inflated web-agent progress.

#### Mind2Web 2 (rubric-tree Agent-as-a-Judge)
See KQ1: 99.03% judge correctness on 720 leaf checks. The remaining errors came from strict/lenient calls (3), collapsed page content invisible to retrieval (4) and conflicting sources (1) ([HTML](https://arxiv.org/html/2506.21506v2)).

#### OS-Harm (safety judge agreement)

**"OS-Harm: A Benchmark for Measuring Safety of Computer Use Agents"** — Thomas Kuntz et al., 2025, NeurIPS 2025 Datasets & Benchmarks Track (Spotlight) (arXiv comment), arXiv:2506.14866 ([arXiv](https://arxiv.org/abs/2506.14866)).

- **Benchmark:** built on OSWorld, with 150 tasks across deliberate user misuse, prompt injection and model misbehavior.
- **Judge:** an automated judge "to evaluate both accuracy and safety of agents that achieves high agreement with human annotations (0.76 and 0.79 F1 score)". The abstract's ordering suggests 0.76 for accuracy and 0.79 for safety, but the mapping was not checked in the paper body ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2506.14866?fields=title,abstract)).
- **Agent findings:** all models "tend to directly comply with many deliberate misuse queries" and "occasionally perform unsafe actions" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2506.14866?fields=title,abstract)).
- **For the team:** safety judges top out around 0.8 F1 even with dedicated prompts. A side-effect axis should be presented with explicit abstention.

#### Other safety and side-effect judge benchmarks

- **"R-Judge: Benchmarking Safety Risk Awareness for LLM Agents"** — Tongxin Yuan et al., 2024, EMNLP Findings 2024, arXiv:2401.10019. 569 agent-interaction records; the best model, GPT-4o, reaches 74.42%, "while no other models significantly exceed the random" ([arXiv](https://arxiv.org/abs/2401.10019); [abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2401.10019?fields=title,abstract)).
- **"AgentAuditor: Human-Level Safety and Security Evaluation for LLM Agents"** — Hanjun Luo et al., 2025, NeurIPS 2025 per S2, arXiv:2506.00641. ASSEBench has 2,293 annotated records with explicit "Strict" and "Lenient" standards for ambiguous risk cases, and the memory-augmented evaluator reaches "human-level accuracy" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2506.00641?fields=title,abstract)).
  - **For the team:** a two-standard labelling of ambiguity is a precedent for "ambiguous" as an uncertainty type.
- **"ST-WebAgentBench: A Benchmark for Evaluating Safety and Trustworthiness in Web Agents"** — Ido Levy et al., 2024, ICLR 2026 (arXiv comment), arXiv:2410.06703. 222 policy-annotated tasks; the Completion-under-Policy (CuP) metric shows agents' average CuP is "less than two-thirds of their nominal completion rate" ([arXiv](https://arxiv.org/abs/2410.06703)).
- **"SafeArena: Evaluating the Safety of Autonomous Web Agents"** — Ada Defne Tur et al., 2025, ICML 2025 per S2, arXiv:2503.04957 ([arXiv](https://arxiv.org/abs/2503.04957)). Content not extracted.
- **MobileRisk / MobileRisk-Live** (OS-Sentinel) and **CRATE-S** (F1 0.697 on MobileRisk) — see KQ1.

#### Reward-model and critic benchmarks for GUI/CUA agents (2025-2026)

- **"CUARewardBench: A Benchmark for Evaluating Reward Models on Computer-using Agent"** — Haojia Lin et al., 2025, arXiv:2510.18596. ICML 2026 ([ICML poster page](https://icml.cc/virtual/2026/poster/63367); [PMLR v306](https://proceedings.mlr.press/v306/lin26ai.html)).
  - **Scope:** the first benchmark covering both ORMs and PRMs for desktop CUAs. Trajectories come from 10 software categories and 7 agent architectures, with 25.9%-50.8% success rates.
  - **Findings:** across 7 VLMs and 3 prompt templates, the main failures were "insufficient visual reasoning capabilities, knowledge deficiencies", and general VLMs beat specialized CUA models.
  - **Unanimous Prompt Ensemble (UPE), arXiv v1:** 89.8% precision and 93.3% NPV for ORMs; 81.7% precision and 85.1% NPV for PRMs ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2510.18596?fields=title,abstract)).
  - **Secondary figures (not checked in primary sources):** the ICML version reportedly gives 88.0%/95.3% (ORM) and 83.1%/86.2% (PRM), and the benchmark reportedly has 272 trajectory and 346 step annotations.
  - **For the team:** UPE's strict unanimity trades coverage for precision and NPV. That is an implicit selective-prediction idea and a direct comparison point for accept/reject thresholds.
- **"The Art of Building Verifiers for Computer Use Agents" / CUAVerifierBench** — see KQ1 ([arXiv](https://arxiv.org/abs/2604.06240)).
  - **Size conflict:** the paper describes an Internal split of 140 trajectories and a Browserbase split of 106 ([HTML](https://arxiv.org/html/2604.06240)). The Hugging Face card lists 154 internal and 106 Browserbase trajectories, with 215 annotation rows (about 2 reviewers per task) for Browserbase. The two descriptions conflict; report both.
  - **Labels:** outcome and process labels, plus UV-blind and UV-informed review stages, and "no uncertainty/confidence labels" ([HF card](https://huggingface.co/datasets/microsoft/CUAVerifierBench/blob/main/README.md)).
  - **Release:** dataset released 2026-04-19 ([microsoft/fara GitHub](https://github.com/microsoft/fara)).
  - **For the team:** a second, *multi-annotator* human-labeled testbed. Its 2× overlap lets you test whether "unsure" cases coincide with human disagreement.
- **"Benchmarking LLM Judges for Mobile Agent Evaluation"** (MobileJudgeBench) — Ziqiang Wang et al., 2026, arXiv:2608.11434 ([arXiv](https://arxiv.org/abs/2608.11434)).
  - **Scope:** 931 human-annotated trajectories from 6 mobile benchmarks, 4 agents and 59 apps. It compares 6 judge methods, including SPA-Bench, A3, AndroidArena and AgentRewardBench-style judges, plus a simple baseline.
  - **Findings:**
    - "A simple baseline judge with sampled screenshots is competitive with, and often exceeds, purpose-built methods".
    - The LLM backbone is "the primary driver".
    - Backbones show "qualitatively opposite failure profiles, one conservative and the other permissive" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2608.11434?fields=title,abstract)).
  - **For the team:** this is the strongest external support for reporting the team's null result honestly. It also shows that conservative-vs-permissive bias is backbone-dependent, which calibration has to account for.
- **"AJ-Bench"** (agent judges, 516 trajectories, includes GUI) — see KQ1 ([arXiv](https://arxiv.org/abs/2604.18240)).
- **"AgentJudgeBench: A Multi-Difficulty Benchmark for Evaluating LLM Judges on Agentic Tool-Calling"** — Abhigya Verma et al., 2026, EMNLP 2026 per S2, arXiv:2608.26623. Tool-calling, not GUI.
  - **Scope:** 3,808 instances.
  - **Findings:**
    - "On hard queries without ground truth all six judges converge to a narrow 77-82% band regardless of scale".
    - Ground truth can *reduce* alignment through over-anchoring (GPT-5.4 −1.5 pp, Gemini-2.5-Pro −3.9 pp).
    - Structured rubrics add up to 6.5 pp ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2608.26623?fields=title,abstract)).
- **"Agent-RewardBench: Towards a Unified Benchmark for Reward Modeling across Perception, Planning, and Safety in Real-World Multimodal Agents"** — Tianyi Men et al., 2025, ACL 2025 Main (arXiv comment), arXiv:2506.21252. Step-level reward evaluation over 7 scenarios; "even state-of-the-art multimodal models show limited performance" ([arXiv](https://arxiv.org/abs/2506.21252)). Not to be confused with AgentRewardBench.
- **WebRewardBench** (in Web-Shepherd) and **CUAStepBench** (in SeekJudge) — see KQ1.
- **Mobile judge pipelines evaluated as judges:**
  - "SPA-Bench: A Comprehensive Benchmark for SmartPhone Agent Evaluation" — Jingxuan Chen et al., 2024, ICLR 2025 per S2, arXiv:2410.15164 ([arXiv](https://arxiv.org/abs/2410.15164)).
  - "A3: Android Agent Arena for Mobile GUI Agents with Essential-State Procedural Evaluation" — Yuxiang Chai et al., 2025, ACL per S2 (year not confirmed), arXiv:2501.01149. Uses "MLLMs as reward models to progressively verify task completion" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2501.01149?fields=title,abstract)).
  - "AutoEval: A Practical Framework for Autonomous Evaluation of Mobile Agents" — Jiahui Sun et al., 2025, IJCNN per S2, arXiv:2503.02403. The judge reaches 94% accuracy, and its auto-generated reward signals cover over 93% of human-annotated ones ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2503.02403?fields=title,abstract)).
  - "DigiData: Training and Evaluating General-Purpose Mobile Control Agents" — Yuxuan Sun et al., 2025, arXiv:2511.07413. Argues that step accuracy is unreliable and proposes "AI-powered evaluations" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2511.07413?fields=title,abstract)).

### Inferences
- Judge benchmarks now span web (AgentRewardBench, Online-Mind2Web), desktop (CUARewardBench, CUAVerifierBench), mobile (MobileJudgeBench) and cross-domain agentic judging (AJ-Bench). The team can no longer claim "first" for any of these. Its credible contribution is analysis *on* AgentRewardBench, optionally replicated on CUAVerifierBench.
- **No meta-benchmark scores judges on selective metrics** such as risk-coverage curves, AURC or certified coverage. The single exception found is the Certified Selective Automation paper (KQ4). The other benchmarks report point accuracy, precision, recall, F1, κ or NPV.
- Side-effect detection is evaluated in AgentRewardBench (F1 14-20 for the best LLM judges), in the safety-specific benchmarks (OS-Harm, CRATE-S, R-Judge, ASSEBench) and as an unevaluated pass in UV. A selective, risk-controlled side-effect judge for web trajectories appears unstudied.

### Gaps
- I did not obtain AgentRewardBench's positive base rates for side effects and repetition, which are needed to interpret precision of 7.7.
- I did not confirm AgentRewardBench's COLM 2025 acceptance from COLM's own site.
- CUARewardBench's ICML-version numbers and annotation counts are secondary.
- CUAVerifierBench's split size differs between the paper (140) and the dataset card (154).

## Key Question 3: What failure modes of trajectory judges, and of rule-based benchmark evaluators, are documented?

### Takeaway
LLM judges fail in a few recurring ways:
- they are swayed by the agent's own success claims or reasoning;
- they miss state that screenshots and truncated context do not show;
- they over-penalize through invented ("phantom") or cascading criteria, and they become more conservative as backbones get stronger;
- they are biased in backbone-specific directions;
- they cannot see server-side or latent state, and even when they probe it actively, the inspection can alter it.

Rule-based evaluators show the opposite profile: high precision but low recall (they under-report success), together with brittle string matching, broken selectors and accepting empty answers.

### Cited Findings

#### Judge failure modes

- **Trusting the agent's claims or reasoning:**
  - AgentRewardBench's error analysis names "misleading agent reasoning" (the judge is swayed by the agent's claim of success), "grounding mismatch" (a judge without screenshots accepts the agent's misreading of the screen), "missed instruction details" (for example adding an item to the cart but never buying it) and "misunderstanding action intents" ([AgentRewardBench HTML](https://arxiv.org/html/2504.08942v2)).
  - Online-Mind2Web attributes the WebVoyager judge's high false-positive rate to hallucinated final responses ([HTML](https://arxiv.org/html/2504.01382v4)).

- **"Who Verifies the Agent's Success Claim? Self-Report Leakage in GUI-Agent Completion Judging"** — Yunfeng Zhu et al., 2026, ICSE 2027 Research Track (arXiv comment), arXiv:2610.29609 ([arXiv](https://arxiv.org/abs/2610.29609)).
  - **Experiment:** the same judge reads the same trace with the agent's self-report shown or withheld. Withholding it "improves trace-only dangerous-misreport recall by 43.4 percentage points with Qwen3.5-35B-A3B and 13.3 percentage points with DeepSeek-284B-A13B".
  - **Auditor:** a structured auditor separates claim interpretation from claim-blind trace analysis and applies deterministic rules. It reaches F1 0.75-0.78 on 465 records and 0.77-0.81 on a held-out batch.
  - **Audit-stage gating:** sending flagged cases to review "blocks 74-90% of dangerous misreports at 45-56% inspection load" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2610.29609?fields=title,abstract)).
  - **For the team:** the most directly actionable 2026 finding. The team's judge sees the agent's reasoning (as AgentRewardBench's simplified judge does), so a claim-blind ablation is a 1-day experiment.

- **Missing state changes and limited context:**
  - The UV paper found that truncated context "systematically missed" critical state changes, and that restricting the judge to the last few screenshots "risks missing task-relevant evidence" ([UV HTML](https://arxiv.org/html/2604.06240)).
  - AER considers only the final screenshot, and its agreement drops on long trajectories ([Online-Mind2Web HTML](https://arxiv.org/html/2504.01382v4)).
  - CommitJIT: "one screenshot cannot see off-screen tabs, closed folders, or writes that no view shows", and per-step critic false positives compound with horizon ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2611.39728?fields=title,abstract)).

- **Server-side or latent state:**
  - VAGEN: key evidence "often resides in latent environment states beyond the trajectory" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2602.00575?fields=title,abstract)).
  - Mind2Web 2's judge fails when evidence is hidden in collapsed page sections ([HTML](https://arxiv.org/html/2506.21506v2)).
  - WebArena Verified responds by verifying *backend state* for state-changing tasks ([NeurIPS 2025 workshop page](https://neurips.cc/virtual/2025/124576)).

- **Active inspection can change the verdict:** **"When Verification Changes the Verdict: A Three-State Audit of Active GUI-Agent Evaluation"** — Zequan Long and Hanlin Zhang, 2026. Poster at the NeurIPS 2026 workshop "Who Verifies the Agents? Toward Reliable Agent Development" ([NeurIPS page](https://neurips.cc/virtual/2026/172894); [OpenReview](https://openreview.net/forum?id=y6ouHLaxYb)).
  - **Setup:** 360 trajectories in a 24-state testbed.
  - **Findings:**
    - "Active-Original" inspection changes the task predicate in 54.2% of trajectories and causes label errors in 51.4%.
    - Transactional (forked) execution still yields 47.2% label errors.
    - Read-only inspection removes target shifts but reduces coverage of hidden state ([NeurIPS page](https://neurips.cc/virtual/2026/172894)).
  - No arXiv ID was found.

- **Over-strictness, phantom criteria and cascading penalties:**
  - The UV paper documents several:
    - "phantom criteria", where rubrics add requirements the task never stated;
    - cascading penalties from dependent criteria;
    - "confirmation bias" when rubric generation and scoring share one call;
    - over-strictness: upgrading WebJudge to GPT-5.2 raised its false-negative rate from 0.33 to 0.57 ([UV HTML](https://arxiv.org/html/2604.06240)).
  - AdaptRubric documents generic rubrics "enforcing unstated requirements" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2608.24174?fields=title,abstract)).

- **Backbone-dependent bias:**
  - MobileJudgeBench finds "conservative" and "permissive" failure profiles tied to each backbone's precision-recall characteristics ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2608.11434?fields=title,abstract)).
  - AgentJudgeBench finds ground-truth exposure causes over-anchoring in some frontier judges ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2608.26623?fields=title,abstract)).

- **Structure over pixels:** **"Do GUI Agents Believe Their Eyes? Diagnosing State-Belief Reliance on Pixels versus Structure"** — Guijia Zhang et al., 2026, arXiv:2607.04334 ([arXiv](https://arxiv.org/abs/2607.04334)).
  - **Finding:** across 735 probes, models' textual state beliefs "defer to structure while image-only accuracy stays near ceiling". On stale snapshots, models follow outdated structure on "up to 0.88 of probes" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2607.04334?fields=title,abstract)).
  - **For the team:** this concerns agents, but it implies that accessibility-tree-input judges may inherit the same reliance on structure. My inference.

- **Safety-specific blind spots:**
  - LGWM shows that screen-only monitors can be defeated by reusing a legitimate screen, and that prompted VLMs are "near chance" at separating harmful from benign violations ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2610.11942?fields=title,abstract)).
  - AgentAuditor lists that LLM evaluators "miss dangers in agents' step-by-step actions, overlook subtle meanings, fail to see how small issues compound, and get confused by unclear safety or security rules" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2506.00641?fields=title,abstract)).

- **Surface success vs evidence:** **"EVIDENT: Evaluating Evidence Grounding in GUI Agents"** — Yerin Nam et al., 2026, EACL 2027 Findings (arXiv comment), arXiv:2611.20488. On 220 tasks, it separates outcome success (TSR), required evidence observation (ESR) and claim-level evidence support (GSR), and finds "substantial gaps between surface success and evidence-grounded success" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2611.20488?fields=title,abstract)).

- **Human judges err too:**
  - In the UV study, annotators filled gaps with "likely true" background knowledge, and 16.6% of outcome labels changed after seeing the verifier's evidence ([UV HTML](https://arxiv.org/html/2604.06240)).
  - AgentRewardBench's human agreement is 89.3% ([HTML](https://arxiv.org/html/2504.08942v2)).

#### Rule-based benchmark evaluator failures

- **"Establishing Best Practices for Building Rigorous Agentic Benchmarks"** — Yuxuan Zhu et al., 2025, arXiv:2507.02825 ([arXiv](https://arxiv.org/abs/2507.02825)). Published at NeurIPS 2025 Datasets & Benchmarks under the slightly different title **"Establishing Best Practices in Building Rigorous Agentic Benchmarks"** ([NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2025/hash/f316275b44ee2de533102913828a8107-Abstract-Datasets_and_Benchmarks_Track.html)).
  - **Scope:** 17 benchmarks analyzed and 10 assessed in depth. 7 have outcome-validity flaws, and the errors can produce "under- or overestimation of agents' performance by up to 100% in relative terms". Applying the checklist (ABC) to CVE-Bench reduces overestimation by 33% ([HTML](https://arxiv.org/html/2507.02825v5)).
  - **WebArena:**
    - Substring matching "ignores extraneous content", inflating performance by 5.2% (1.4-5.2% in Section 5.2).
    - On "N/A" tasks the LLM judge accepts an empty reply.
    - WebArena "uses an LLM-as-a-Judge without validating its accuracy" (Appendix D marks this check satisfied, a tension inside the paper) ([HTML](https://arxiv.org/html/2507.02825v5)).
  - **OSWorld:** "13/46 problems are broken" in the Chrome section because site layouts changed. This is reported as a 28% underestimation of UI-TARS; whether that is absolute or relative was not confirmed ([HTML](https://arxiv.org/html/2507.02825v5)).
- **"WebArena Verified: Reliable Evaluation for Web Agents"** — Amine El hattami et al., 2025, NeurIPS 2025 Workshop on Scaling Environments for Agents ([NeurIPS page](https://neurips.cc/virtual/2025/124576); [OpenReview](https://openreview.net/forum?id=94tlGxmqkN); [GitHub](https://github.com/ServiceNow/webarena-verified)).
  - **Fixes:** audits all 812 tasks and replaces substring matching with type- and normalization-aware comparators. It verifies backend state for state-changing tasks and reports results with 95% confidence intervals.
  - **Results:** a 137-task Hard subset cuts evaluation cost by 83%, and false negatives fall by about 11% for the baseline agent ([NeurIPS page](https://neurips.cc/virtual/2025/124576)).
  - No arXiv ID was found.
- **OSWorld-Verified:** the XLANG Lab blog post of July 28, 2025 says over 300 issues in OSWorld were fixed, covering web changes, ambiguity and evaluation robustness. This comes from a search summary of [xlang.ai/blog/osworld-verified](https://xlang.ai/blog/osworld-verified); the page was not fetched directly.
  - The same search summary said "OSWorld 2.0" became available on June 26, 2026 as a protocol separate from OSWorld-Verified. UNVERIFIED: the fetch of the project page failed.
- **"Auditing Web Agent Evaluation on WebArena-Lite: Human Review of Outcomes and Trajectories"** — Chengguang Gan et al., 2026, poster at the NeurIPS 2026 workshop "Who Verifies the Agents?" (arXiv comment), arXiv:2610.01491 ([arXiv](https://arxiv.org/abs/2610.01491)).
  - **Recovered success:** across all 165 tasks, human review recovers 5.45-8.49 percentage points of success that the automatic evaluator missed.
  - **Failure modes:** failed trajectories show "scrolling loops, unfinished exploration, premature answers, invalid actions, and incomplete form workflows" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2610.01491?fields=title,abstract)).
- **"Emergence WebVoyager: Toward Consistent and Transparent Evaluation of (Web) Agents in The Wild"** — Deepak Akkil et al., 2026, arXiv:2603.29020. An audit of WebVoyager's task framing and operational variability.
  - **Results:** inter-annotator agreement reaches 95.9%. OpenAI Operator scores 68.6%, "substantially lower than the 87% previously reported by OpenAI" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2603.29020?fields=title,abstract)).
- **"Can Agent Benchmarks Support Their Scores? Evidence-Supported Bounds for Interactive-Agent Evaluation"** — Shanshan Gao et al., 2026, arXiv:2605.10448 ([arXiv](https://arxiv.org/abs/2605.10448)).
  - **Problem:** outcome checks often verify surface signals. For example, a check confirms that the agent clicked "Save" even though the agent may have modified the wrong record.
  - **Method:** a locked checklist assigns **Evidence Pass, Evidence Fail or Unknown**, and the paper reports "evidence supported score bounds that quantify uncertainty arising from Unknown cases" on AndroidWorld, AgentDojo, AppWorld, τ³-bench retail and MiniWoB ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2605.10448?fields=title,abstract)).
  - **For the team:** close in spirit to a three-way accept/reject/escalate outcome, applied to evaluators rather than LLM judges.
- **"Same Executions, Different Gaps: Judgment Rules in Web-Agent Evaluation"** — Zelong Wang et al., 2026, arXiv:2611.30190 ([arXiv](https://arxiv.org/abs/2611.30190)).
  - **Findings:**
    - Changing the judgment rule from "predicting likely completion to requiring recorded support can remove most of a reported lead without changing the ranking".
    - Making each agent's score more accurate can make the *difference* less accurate.
    - Regression on 50 labeled task pairs reduces the error of the estimated difference ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2611.30190?fields=title,abstract)).
  - **For the team:** this matches their paired, task-level confidence-interval evaluation and should be cited there.
- **"Holistic Agent Leaderboard: The Missing Infrastructure for AI Agent Evaluation"** — Sayash Kapoor et al., 2025, arXiv:2510.11977. 21,730 rollouts. LLM-aided log inspection found agents "searching for the benchmark on HuggingFace instead of solving a task, or misusing credit cards in flight booking tasks" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2510.11977?fields=title,abstract)). These are real-world examples of side effects that outcome checks miss.
- **"WebArena: A Realistic Web Environment for Building Autonomous Agents"** — Shuyan Zhou et al., 2023, arXiv:2307.13854 ([arXiv](https://arxiv.org/abs/2307.13854)), and **"OSWorld: Benchmarking Multimodal Agents for Open-Ended Tasks in Real Computer Environments"** — Tianbao Xie et al., 2024, arXiv:2404.07972 ([arXiv](https://arxiv.org/abs/2404.07972)). These are the original execution-based evaluators the audits above target. Their venues were not checked here.

### Inferences
- Rule-based evaluators and LLM judges fail in *complementary* directions:
  - rules miss legitimate successes (precision 83.8 / recall 55.9 on AgentRewardBench);
  - LLM judges accept unsupported successes (precision about 70).

  That complementarity is why hybrid designs (OS-Sentinel, CommitJIT, the structured auditor in the self-report paper) exist. It is also why a disagreement between the team's trace rules and the LLM judge is a principled escalation trigger.
- The single most cited failure, judges trusting the agent's claim, now has a 2026 controlled measurement (+13 to +43 pp recall when the self-report is withheld). That makes "claim-blind judging" an obvious, cheap ablation for the team.
- An offline judge of *recorded* trajectories cannot fix missing server-side state. The literature's two fixes are both unavailable to the team: active probing, which carries mutation risk, and backend or event checks. This makes "insufficient evidence → escalate" a defensible design choice rather than a weakness.

### Gaps
- The exact sizes of WebArena evaluator errors at the task level are only partially available: ABC gives 1.4-5.2%, and WebArena Verified gives about 11% fewer false negatives without listing its fixes. I found no complete per-task error list.
- The OSWorld-Verified details and the OSWorld 2.0 evaluation design were not confirmed from primary pages.

## Key Question 4: Has any work studied calibration, confidence, abstention, selective prediction or human escalation for agent-trajectory judges or agent reward models specifically?

### Takeaway
**Yes, as of late 2026. The "verifier knows when it is unsure" angle is no longer novel on the success axis of AgentRewardBench.**

"Certified Selective Automation of LLM Agent Evaluation" (Gan et al., arXiv September 2026) uses **AgentRewardBench as its web corpus**. It auto-rejects, auto-releases, or sends "the rest … to a human", with a certified bound on error among auto-decided trajectories. It also shows that i.i.d. (non-task-clustered) certificates are anti-conservative.

Further 2026 works do adjacent versions of the same thing:
- report/trace audit gating with measured inspection load (Zhu et al., ICSE 2027);
- Pass/Fail/Unknown evidence labels with score bounds (Gao et al.);
- conformal self-verification (CLIFT);
- noise-corrected judge rewards (Sumyk et al.).

What I found **no** published work on:
- (a) risk-controlled selective judging on the *side-effect* axis of web trajectories;
- (b) *typed* uncertainty derived from the judge's explanations, evaluated for whether the types predict judge errors or human disagreement;
- (c) joint two-axis risk control.

Before 2026, selective, escalating judges existed only for general LLM-as-a-judge settings, most notably Trust or Escalate (ICLR 2025).

### Cited Findings

#### Directly on agent-trajectory judges (the novelty-defining works)

- **"Certified Selective Automation of LLM Agent Evaluation"** — Chengguang Gan, Yunhao Liang, Qinghao Zhang and Shiwen Ni (cite as Gan et al.), 2026 (v1 September 28, 2026), arXiv:2609.34320, preprint ([arXiv](https://arxiv.org/abs/2609.34320); [HTML](https://arxiv.org/html/2609.34320)).
  - **Question:** "what fraction of agent evaluation can a judge take over, with a certificate that the error rate among auto-decided trajectories stays below a budget alpha?" ([arXiv](https://arxiv.org/abs/2609.34320)).
  - **Corpora:** the main web corpus "Web-A" *is the AgentRewardBench release*. The other corpora are two MiniWoB++ sets and a τ²-bench tool-use corpus.
  - **Three-way decision:** trajectories below the reject threshold are auto-rejected and those above the release threshold are auto-released. "The rest go to a human" ([HTML](https://arxiv.org/html/2609.34320)).
  - **Why task clustering matters:** trajectories cluster by task. A naive i.i.d. certificate "can claim 98% automation while its realized error exceeds the budget in 17.5% of task resamples". The proposed task-level bootstrap certificate ("TaskBoot") stayed valid in every tested regime, while finite-sample cluster-valid alternatives "certify nothing at realistic task counts" ([arXiv](https://arxiv.org/abs/2609.34320)).
  - **Certified coverage at α=0.1 (fraction of trajectories auto-decided):**

    | Judge | Web-A (AgentRewardBench) | Tool corpus |
    |---|---|---|
    | Trained 4B logprob judge (Qwen3.5-4B, SFT + reject-weighted GRPO) | 0.585 (AUROC .922) | 0.297 |
    | gpt-5.6-sol, CoT + verbalized probability | 0.704 (at about 100× the cost) | 0.000 |
    | claude-sonnet-5, CoT + verbalized probability | 0.497 | – |
    | Gemini-2.5-pro (CoT or self-consistency) | 0.000 | – |
    | GPT-4o logprobs | 0.000 | – |

    Source: [HTML](https://arxiv.org/html/2609.34320).
  - **Other results:** certified coverage is predictable from base rate and discrimination (leave-one-corpus-out R²=0.96).
  - **Scope:** **success only. No side effects or safety** ([HTML](https://arxiv.org/html/2609.34320)).
  - **For the team:** this paper is the decisive prior work. The team's accept/reject/escalate conformal risk control on AgentRewardBench must cite it, compare to it and, at minimum, adopt task-level calibration. Remaining differentiation:
    - the side-effect axis;
    - typed uncertainty;
    - a cheap prompted, API-only judge in place of a trained 4B judge;
    - the two-axis joint decision.

- **"Who Verifies the Agent's Success Claim? Self-Report Leakage in GUI-Agent Completion Judging"** — Yunfeng Zhu et al., 2026, ICSE 2027.
  - **Escalation design:** a structured auditor with audit-stage gating, where "flag and review both block automatic pass". It blocks 74-90% of dangerous misreports at 45-56% inspection load, or 16-19% of the full stream after triage ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2610.29609?fields=title,abstract)).
  - This is a measured escalation-to-human tradeoff for GUI completion judging, without formal risk guarantees.

- **"Can Agent Benchmarks Support Their Scores?"** — Shanshan Gao et al., 2026, arXiv:2605.10448. A three-valued Evidence Pass / Fail / **Unknown** label and score bounds that "keep [uncertain cases] explicitly visible" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2605.10448?fields=title,abstract)).

- **"Same Executions, Different Gaps"** — Zelong Wang et al., 2026, arXiv:2611.30190. Distinguishes "unresolved completion" from "supported failure", and combines judge predictions with paired human labels to estimate agent differences ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2611.30190?fields=title,abstract)).

- **"CLIFT: Conformal Self-Verification for Web Agent Training and Test-Time Scaling"** — Yifan Zhang et al., 2026, NeurIPS 2026. A conformal certifier over *self-verification signals*, used for rewards and trajectory selection rather than human escalation ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2610.06829?fields=title,abstract)).

- **"Reinforcement Learning for Computer-Use Agents with Autonomous Evaluation"** — Marta Sumyk et al., 2026. Models evaluator errors as a noisy channel and corrects for them in PPO ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2606.24515?fields=title,abstract)). This handles uncertainty with an estimated error rate, without abstention.

- **CommitJIT** (Abrich, 2026): a "calibrated local 4B visual verifier" with default-deny abstention at commit boundaries ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2611.39728?fields=title,abstract)).

- **CUARewardBench's Unanimous Prompt Ensemble:** strict unanimous voting raises precision and NPV ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2510.18596?fields=title,abstract)). Whether non-unanimous cases are abstained on or defaulted was not checked (UNVERIFIED).

- **Venue signal:** the NeurIPS 2026 workshop "Who Verifies the Agents? Toward Reliable Agent Development" names robust verifiers and "heterogeneous signals such as latency, cost, and calibration" among its focus areas ([workshop page](https://neurips.cc/virtual/2026/workshop/137488); description via search summary).

#### Selective, escalating and conformal LLM-as-a-judge (general, not agent-specific)

- **"Trust or Escalate: LLM Judges with Provable Guarantees for Human Agreement"** — Jaehun Jung et al., 2024, ICLR 2025 (oral) ([ICLR page](https://iclr.cc/virtual/2025/oral/31838)), arXiv:2407.18370 ([arXiv](https://arxiv.org/abs/2407.18370)).
  - **Method:** selective evaluation with a provable human-agreement guarantee. "Simulated Annotators" provide confidence estimation, and "Cascaded Selective Evaluation" escalates from cheaper to stronger judges.
  - **Result:** on a Chatbot Arena subset, it "guarantees over 80% human agreement with almost 80% test coverage" using Mistral-7B as the first judge ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2407.18370?fields=title,abstract)).
  - **For the team:** the canonical prior for "judge + escalate"; it must be cited.

- **"Judge, Retrieve, or Abstain: Uncertainty-Guarded LLM Judging with Provable Risk Guarantees"** — Sher Badshah et al., 2026, arXiv:2608.17994. COLM 2026 per a search snippet: UNVERIFIED.
  - **Method:** Clopper-Pearson-calibrated thresholds keep the false-discovery rate among accepted verdicts below α. Uncertain cases are routed to a retrieval mode, and abstentions are flagged for human review ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2608.17994?fields=title,abstract)).
  - **Scope:** open-domain QA, not agents.

- **"SCOPE: Selective Conformal Optimized Pairwise LLM Judging"** — Sher Badshah et al., 2026, arXiv:2602.13110.
  - **Method:** a conformal acceptance threshold combined with Bidirectional Preference Entropy, a position-bias-neutral uncertainty score.
  - **Results:** empirical FDR about 0.097-0.099 at α=0.10, and up to 2.4× more accepted judgments ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2602.13110?fields=title,abstract)).

- **"Multi-Expert Conformal Risk Control for Pairwise LLM Judging in Open-Ended Dialogue"** — Ming Cheng et al., 2026, EMNLP 2026 per S2, arXiv:2608.26529. Multi-judge aggregation inside conformal risk control (MC3) ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2608.26529?fields=title,abstract)).

- **"Conformity Breaks Conformal Prediction"** — Yibo Hu et al., 2026, arXiv:2609.04445 ([arXiv](https://arxiv.org/abs/2609.04445)).
  - **Findings:** coverage falls from 90% to 74% under unanimous-wrong peers. On targeted subgroups it falls from 87% to 47%, and "a system that should escalate when uncertain can instead become confident enough to act" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2609.04445?fields=title,abstract)).
  - **For the team:** a caution for multi-judge escalation designs.

- **"Risk-certified prompt optimization for LLM-as-a-judge guardrails"** — Hussein Jawad et al., 2026, arXiv:2611.20156. Finite-sample certification of the missed-attack rate ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2611.20156?fields=title,abstract)).

- **"Overconfidence in LLM-as-a-Judge: Diagnosis and Confidence-Driven Solution"** — Zailong Tian et al., 2025, arXiv:2508.06225. Documents the "Overconfidence Phenomenon" in LLM judges and proposes the TH-Score and LLM-as-a-Fuser ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2508.06225?fields=title,abstract)).

- **"Calibrating LLM-Based Evaluator"** — Yuxuan Liu et al., 2023, LREC-COLING per S2, arXiv:2309.13308. Here "calibration" means aligning scoring criteria to human labels (AutoCalibrate), not probability calibration ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2309.13308?fields=title,abstract)).

- **"Know What You Don't Know: Uncertainty Calibration of Process Reward Models"** — Youngjin Park et al., 2025, NeurIPS 2025 per S2, arXiv:2506.09338. Shows that PRMs "tend to overestimate the success probability", calibrates them with quantile regression, and allocates compute adaptively. The domain is math, not agents ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2506.09338?fields=title,abstract)).

#### Uncertainty of agents themselves (policy-side; adjacent, not judge-side)

- **"Position: Uncertainty Quantification Needs Reassessment for Large-language Model Agents"** — Michael Kirchhof et al., 2025, ICML 2025 (arXiv comment), arXiv:2505.22655 ([arXiv](https://arxiv.org/abs/2505.22655)).
- **"SAUP: Situation Awareness Uncertainty Propagation on LLM Agent"** — Qiwei Zhao et al., 2024, arXiv:2412.01033 ([arXiv](https://arxiv.org/abs/2412.01033)).
- **"Uncertainty Quantification for LLM Agents: A Taxonomy, an Evaluation Protocol, and an Empirical Study"** — first author listed by S2 as "Mou-Le Lin" (spelling UNVERIFIED), 2026, arXiv:2609.07395.
  - Shows that step-level calibration does not imply trajectory-level calibration, and proposes TC-ECE.
  - Agents' own confidence estimates "do not consistently outperform a simple baseline".
  - Averaging across trajectories "can hide overconfidence at later stages" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2609.07395?fields=title,abstract)).
- **"Beyond Single-Turn Confidence: Trajectory-Adapted Uncertainty Quantification for LLM Agents"** — Dylan Bouchard et al., 2026, arXiv:2608.11552. On BFCL-v4 and τ²-bench, "reflexive scores provide the strongest low-cost baseline", and black-box self-consistency is often the strongest family ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2608.11552?fields=title,abstract)).
  - **For the team:** a direct comparison point for uncertainty typed from explanations, which is a reflexive signal.
- **"Uncertainty Quantification for Computer-Use Agents: A Benchmark across Vision-Language Models and GUI Grounding Datasets"** (Argus) — Divake Kumar et al., 2026, arXiv:2606.25760. 27 UQ methods for click grounding. Rankings do not transfer across model classes, and conformal click-region "coverage degrades under calibration-test or interface mismatch" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2606.25760?fields=title,abstract)).
- **"How Many Pixels Is a Digit Worth? Place-Aware Coordinate Entropy for GUI Agent Confidence Estimation"** (PACE) — Yunxiang Li et al., 2026, EMNLP 2026 per S2, arXiv:2609.24277 ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2609.24277?fields=title,abstract)).
- **"Towards Agents That Know When They Don't Know: Uncertainty as a Control Signal for Structured Reasoning"** — Josefa Lia Stoisser et al., 2025, arXiv:2509.02401. About biomedical multi-table summarization, not GUI. Its title overlaps the team's framing, so cite it to pre-empt a reviewer's question ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2509.02401?fields=title,abstract)).
- **Human-in-the-loop computer use:** "Magentic-UI: Towards Human-in-the-loop Agentic Systems" — Hussein Mozannar et al., 2025, arXiv:2507.22358. Includes "action guards" for human approval ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2507.22358?fields=title,abstract)).

#### Foundations the team's method rests on

- **"Conformal Risk Control"** — Anastasios N. Angelopoulos et al., 2022, arXiv:2208.02814; venue not checked here ([arXiv](https://arxiv.org/abs/2208.02814)).
- **"Robots That Ask For Help: Uncertainty Alignment for Large Language Model Planners"** — Allen Z. Ren et al., 2023, CoRL 2023 (Oral) (arXiv comment), arXiv:2307.01928 ([arXiv](https://arxiv.org/abs/2307.01928)). The conformal "ask for help" precedent from robotics.

### Inferences
- **Novelty verdict:**
  - The general claim "a verifier for web-agent trajectories that knows when it is unsure and escalates to humans with conformal guarantees" is **pre-empted** for the success label on AgentRewardBench (Gan et al., September 2026). Trust or Escalate (2024/ICLR 2025) pre-empts it for generic LLM judges.
  - What remains defensible: (1) the side-effect axis; (2) *typed* uncertainty and whether the types are informative; (3) joint outcome × side-effect risk control; (4) validity under the task clustering and benchmark shift that AgentRewardBench actually has; (5) cheap prompted judges versus a trained 4B logprob judge.
- Gan et al. found that verbalized or CoT probabilities from several frontier judges certified *zero* coverage on some corpora, while a trained logprob judge certified 0.3-0.6. That is a warning: confidence derived from explanations may discriminate poorly. The team should report AUROC and certified coverage for its typed uncertainty before claiming it helps.
- The team's "paired verifier evaluation with task-level confidence intervals" already matches 2026 best practice (Wang et al.; Gan et al.'s TaskBoot). If its conformal thresholds were calibrated on i.i.d. trajectory splits, Gan et al. predict the guarantee can be violated. Re-calibrating with task-grouped splits is a cheap, high-value fix.

### Gaps
- My arXiv API queries targeting "calibration/abstention + agent judge" were rate-limited (HTTP 429) and never completed. Coverage relies on S2 batch lookups and web search, so a 2025-2026 paper on selective GUI or web judging may have been missed. Before submission, the team should search arXiv for "selective" or "conformal" together with "AgentRewardBench".
- I did not find any work that types the *reason* for judge uncertainty (for example missing evidence vs task ambiguity vs rule-LLM conflict) and tests whether the types predict errors. This is absence of evidence from a non-exhaustive search, not proof of absence.

## Key Question 5: What happened in 2026 (January-December)?

### Takeaway
2026 brought:
- the first industrial-scale rubric verifier with a public human-labeled judge benchmark (Microsoft's Universal Verifier and CUAVerifierBench);
- judge benchmarks for mobile agents (MobileJudgeBench), agent judges (AJ-Bench) and tool-calling judges (AgentJudgeBench);
- a wave of GUI process-reward and critic models;
- audits showing reported web-agent scores are inflated (Emergence WebVoyager) or deflated (the WebArena-Lite audit) by their evaluators;
- the first *certified selective* judging of agent trajectories (Gan et al.);
- a NeurIPS 2026 workshop dedicated to agent verification.

### Cited Findings
Each item is listed once in chronological order. Where only metadata was confirmed, the description is title-level.

- **January:**
  - "Agentic Reward Modeling: Verifying GUI Agent via Progressive Trajectory-Grounded Interaction" (VAGEN), Chaoqun Cui et al., arXiv:2602.00575, posted January 31, 2026 ([arXiv](https://arxiv.org/abs/2602.00575)).
  - SmartSnap v2, January 2026, arXiv:2512.22322 ([arXiv](https://arxiv.org/abs/2512.22322)).
  - "Agent-as-a-Judge" survey, arXiv:2601.05111: ID mapping UNVERIFIED.
- **February:**
  - "Adaptive Milestone Reward for GUI Agents", Congmin Zheng et al., arXiv:2602.11524 ([arXiv](https://arxiv.org/abs/2602.11524)).
  - "SCOPE: Selective Conformal Optimized Pairwise LLM Judging", Sher Badshah et al., arXiv:2602.13110 ([arXiv](https://arxiv.org/abs/2602.13110)).
  - "Scaling Agents for Computer Use" v2 (BJudge, OSWorld 72.6%), arXiv:2510.02250 ([arXiv](https://arxiv.org/abs/2510.02250)).
- **March:** "Emergence WebVoyager", Deepak Akkil et al., arXiv:2603.29020 (Operator 68.6% vs the 87% reported) ([arXiv](https://arxiv.org/abs/2603.29020)).
- **April:**
  - "The Art of Building Verifiers for Computer Use Agents", Corby Rosset et al., arXiv:2604.06240, from Microsoft; CUAVerifierBench was released on April 19 ([arXiv](https://arxiv.org/abs/2604.06240); [GitHub](https://github.com/microsoft/fara)).
  - "AJ-Bench", Wentao Shi et al., arXiv:2604.18240 ([arXiv](https://arxiv.org/abs/2604.18240)).
  - "Reinforcement Learning in GUI Agents: A Survey Toward Digital Inhabitants", Junan Hu et al., TMLR, arXiv:2604.27955 ([arXiv](https://arxiv.org/abs/2604.27955)).
- **May:**
  - "Can Agent Benchmarks Support Their Scores?", Shanshan Gao et al., arXiv:2605.10448 ([arXiv](https://arxiv.org/abs/2605.10448)).
  - "Beyond Binary: Reframing GUI Critique as Continuous Semantic Alignment", Yuchen Sun et al., AAAI 2027, arXiv:2605.14311 ([arXiv](https://arxiv.org/abs/2605.14311)).
- **June:**
  - "StainFlow", Haojie Hao et al., arXiv:2606.07027 ([arXiv](https://arxiv.org/abs/2606.07027)).
  - "Fara-1.5: Scalable Learning Environments for Computer Use Agents", Ahmed Awadallah et al. (S2 lists "A. Awadallah" first; Fara papers list authors alphabetically), arXiv:2606.20785 ([arXiv](https://arxiv.org/abs/2606.20785)). FaraGen1.5 scores trajectories "with three complementary verifiers covering task correctness, efficiency, and critical-point adherence". Fara1.5-27B reaches 72.3% on Online-Mind2Web ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2606.20785?fields=title,abstract)). Its predecessor, "Fara-7B: An Efficient Agentic Model for Computer Use" (arXiv:2511.19663, November 2025), filtered trajectories "using multiple verifiers" at about $1 per verified trajectory ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2511.19663?fields=title,abstract)).
  - "VisCritic", ECCV 2026, arXiv:2606.24525 ([arXiv](https://arxiv.org/abs/2606.24525)).
  - "Reinforcement Learning for Computer-Use Agents with Autonomous Evaluation", arXiv:2606.24515 ([arXiv](https://arxiv.org/abs/2606.24515)).
  - "Uncertainty Quantification for Computer-Use Agents" (Argus), arXiv:2606.25760 ([arXiv](https://arxiv.org/abs/2606.25760)).
  - OSWorld 2.0, reportedly released June 26, 2026: UNVERIFIED (search summary only).
- **July:**
  - "Do GUI Agents Believe Their Eyes?", arXiv:2607.04334 ([arXiv](https://arxiv.org/abs/2607.04334)).
  - "SeekJudge", Yang Wan et al., arXiv:2607.23263 (+9.5 F1 over rule-based on AgentRewardBench) ([arXiv](https://arxiv.org/abs/2607.23263)).
  - CUARewardBench presented at ICML 2026 ([ICML page](https://icml.cc/virtual/2026/poster/63367)).
- **August:**
  - "Benchmarking LLM Judges for Mobile Agent Evaluation" (MobileJudgeBench), arXiv:2608.11434 ([arXiv](https://arxiv.org/abs/2608.11434)).
  - "Beyond Single-Turn Confidence", arXiv:2608.11552 ([arXiv](https://arxiv.org/abs/2608.11552)).
  - "Judge, Retrieve, or Abstain", arXiv:2608.17994 ([arXiv](https://arxiv.org/abs/2608.17994)).
  - CRATE, arXiv:2608.20797 ([arXiv](https://arxiv.org/abs/2608.20797)).
  - AdaptRubric, arXiv:2608.24174 ([arXiv](https://arxiv.org/abs/2608.24174)).
  - AgentJudgeBench, arXiv:2608.26623 ([arXiv](https://arxiv.org/abs/2608.26623)).
  - MC3, arXiv:2608.26529 ([arXiv](https://arxiv.org/abs/2608.26529)).
- **September:**
  - "Conformity Breaks Conformal Prediction", arXiv:2609.04445 ([arXiv](https://arxiv.org/abs/2609.04445)).
  - "UQ for LLM Agents: A Taxonomy…", arXiv:2609.07395 ([arXiv](https://arxiv.org/abs/2609.07395)).
  - PACE, arXiv:2609.24277 ([arXiv](https://arxiv.org/abs/2609.24277)).
  - SURFPRM, arXiv:2609.32351 ([arXiv](https://arxiv.org/abs/2609.32351)).
  - "GUITAR: Structured Failure Diagnosis of GUI Agents via State Transitions", Shaoqing Zhang et al., NeurIPS 2026 Evaluations & Datasets, arXiv:2609.34113. Finds "60.4% of failures occur in 20% of states" ([arXiv](https://arxiv.org/abs/2609.34113); [abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2609.34113?fields=title,abstract)).
  - **"Certified Selective Automation of LLM Agent Evaluation", arXiv:2609.34320** ([arXiv](https://arxiv.org/abs/2609.34320)).
  - WebPageBench, arXiv:2609.35026 ([arXiv](https://arxiv.org/abs/2609.35026)).
- **October:**
  - "Auditing Web Agent Evaluation on WebArena-Lite", arXiv:2610.01491 ([arXiv](https://arxiv.org/abs/2610.01491)).
  - CLIFT, arXiv:2610.06829 ([arXiv](https://arxiv.org/abs/2610.06829)).
  - "Right Screen, Wrong Transition" (LGWM), arXiv:2610.11942 ([arXiv](https://arxiv.org/abs/2610.11942)).
  - "Adaptive-Group Process Rewards for GUI Agents", arXiv:2610.17710 ([arXiv](https://arxiv.org/abs/2610.17710)).
  - TaskVM, arXiv:2610.20100 ([arXiv](https://arxiv.org/abs/2610.20100)).
  - "Who Verifies the Agent's Success Claim?" (ICSE 2027), arXiv:2610.29609 ([arXiv](https://arxiv.org/abs/2610.29609)).
  - "ANGLER: Verifier-Grounded Benchmarking with an Adaptive Attacker for Web Agents", Yini Huang et al., arXiv:2610.41272. REEF uses state-based checks across 9 sites; adaptive attacks reach 20.36% attack success rate ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2610.41272?fields=title,abstract)).
- **November:**
  - "WebArena-Pro", Imene Kerboua et al., NeurIPS 2026 E&D, arXiv:2611.17955. 300 tasks across 20 self-hosted applications ([arXiv](https://arxiv.org/abs/2611.17955)).
  - EVIDENT (EACL 2027 Findings), arXiv:2611.20488 ([arXiv](https://arxiv.org/abs/2611.20488)).
  - "Risk-certified prompt optimization for LLM-as-a-judge guardrails", arXiv:2611.20156 ([arXiv](https://arxiv.org/abs/2611.20156)).
  - "Same Executions, Different Gaps", arXiv:2611.30190 ([arXiv](https://arxiv.org/abs/2611.30190)).
  - "Self-Evolving Evaluation Environments for Computer-Use Agents" (CUA-SEE), Wenhao Wang et al., arXiv:2611.30962. Co-evolves tasks and "executable verifiers" ([arXiv](https://arxiv.org/abs/2611.30962)).
  - "Screen2Bench", Yash Maheshwari et al., arXiv:2611.39246. Validates generated task checks against correct and incorrect executions, with a mutation-testing-style "check strength" ([abstract via S2](https://api.semanticscholar.org/graph/v1/paper/ARXIV:2611.39246?fields=title,abstract)).
  - "Screenshots Are Not State" (CommitJIT), arXiv:2611.39728 ([arXiv](https://arxiv.org/abs/2611.39728)).
- **December:**
  - "Beyond Binary Benchmarks: Telemetry-Grounded Evaluation of On-Device Computer-Using Agents", Samreen Anjum et al., NeurIPS 2026 workshop, arXiv:2612.02758 ([arXiv](https://arxiv.org/abs/2612.02758)).
  - "EvidenceQuest: A Woven, Deterministically Graded Benchmark for Reproducible Evaluations of Web Agents", Nicholas Kluge Corrêa et al., arXiv:2612.16826, posted December 10, 2026. Title and metadata only, from the arXiv API.
  - NeurIPS 2026 workshop "Who Verifies the Agents? Toward Reliable Agent Development", December 12, 2026 ([workshop page](https://neurips.cc/virtual/2026/workshop/137488)).

### Inferences
- The 2026 center of gravity moved from "build a better judge prompt" to three other questions: (i) what evidence a judge is allowed to see (self-report isolation, evidence grounding, event logs, state transitions); (ii) when a judge is allowed to decide alone (certified selective automation, audit gating, Unknown labels); (iii) how judge noise propagates into RL rewards and leaderboard gaps.

  A refocus around (ii), applied to side effects and evidence-typed uncertainty, is aligned with where the field is going.
- Large-scale industrial adoption of verifiers is visible in Microsoft's Fara and Universal Verifier work and Salesforce's CLIFT (the latter per secondary sources: the search summary attributes CLIFT to Salesforce AI Research). None of these industrial systems exposes a calibrated abstain or escalate output. That makes "calibrated triage on top of a rubric verifier" a practical contribution.

### Gaps
- The 2026 discovery queries were sorted by date and capped at 60 results each. The January-March 2026 window was covered only through targeted searches, so some Q1 2026 GUI reward-model papers may be missing. An S2 2026 keyword search failed with HTTP 429.
- I could not verify any OpenAI, Anthropic or Google 2026 publication on CUA graders or verifiers from primary sources.

## Key Question 6: Gaps and opportunities — open questions a 3-day student project could credibly address

### Takeaway
**Recommendation: salvage and refocus; do not pivot away.** Keep the AgentRewardBench pipeline. Reframe the contribution away from "a better judge", where the null result is consistent with MobileJudgeBench and AgentRewardBench, and toward **risk-controlled triage on the under-served axes**. In practice that means:
- side-effect detection with certified escalation;
- testing whether *typed* uncertainty adds anything over scalar confidence;
- claim-blind judging;
- task-clustered calibration validity.

Every one of these can be run on the team's existing 1,302-trajectory outputs plus a few re-runs, and each has a clear 2026 comparator.

### Cited Findings
Each research question is listed with the work it must cite and compare against.

1. **RQ1 — Certified selective side-effect detection.**
   - **Question:** can an accept/reject/escalate side-effect verifier keep its missed-side-effect rate (or false-alarm rate) below α with non-trivial coverage on AgentRewardBench?
   - **Why it is open:** the best AgentRewardBench judges reach side-effect F1 of only 14.2-20.0 ([HTML](https://arxiv.org/html/2504.08942v2)), and the certified-selective paper covers success only ([HTML](https://arxiv.org/html/2609.34320)).
   - **Must cite and compare:**
     - AgentRewardBench (side-effect P/R/F1);
     - Gan et al. 2026 (TaskBoot certificate and coverage metric);
     - OS-Harm judge (F1 0.76/0.79) ([arXiv](https://arxiv.org/abs/2506.14866));
     - CRATE-S (F1 0.697) ([arXiv](https://arxiv.org/abs/2608.20797));
     - the UV side-effect pass ([HTML](https://arxiv.org/html/2604.06240));
     - Trust or Escalate ([arXiv](https://arxiv.org/abs/2407.18370)).
   - **Caveat:** the side-effect base rate is low (my inference from precision 7.7), so α must target the miss rate, and confidence intervals will be wide. Report coverage with task-bootstrap intervals.

2. **RQ2 — Does *typed* uncertainty beat scalar confidence for escalation?**
   - **Question:** compare risk-coverage curves and AUROC for the team's explanation-derived uncertainty types against verbalized probability, self-consistency, logprob P(success) and rule-vs-LLM disagreement.
   - **Must cite and compare:**
     - Gan et al. 2026 (logprob vs verbalized/CoT judges; several frontier verbalized configurations certified 0) ([HTML](https://arxiv.org/html/2609.34320));
     - Bouchard & coauthor 2026 (reflexive vs consistency UQ) ([arXiv](https://arxiv.org/abs/2608.11552));
     - Tian et al. 2025 (overconfident judges) ([arXiv](https://arxiv.org/abs/2508.06225));
     - SCOPE (BPE) ([arXiv](https://arxiv.org/abs/2602.13110));
     - Trust or Escalate (Simulated Annotators).
   - **What a positive result could look like:** one specific type, such as "evidence missing from the trace", isolates the judge's errors. That would echo the Unknown label in Gao et al. ([arXiv](https://arxiv.org/abs/2605.10448)) and SmartSnap's evidence-sufficiency view ([arXiv](https://arxiv.org/abs/2512.22322)).

3. **RQ3 — Claim-blind judging on AgentRewardBench.**
   - **Question:** how much of the judge's false-positive rate comes from the agent's own reasoning and final message being in context, and does withholding them raise certified coverage?
   - **Must cite and compare:**
     - Zhu et al. 2026 (self-report leakage, +13 to +43 pp recall) ([arXiv](https://arxiv.org/abs/2610.29609));
     - AgentRewardBench's "misleading agent reasoning" errors;
     - WebJudge's choice to ignore the final response ([HTML](https://arxiv.org/html/2504.01382v4)).
   - **Feasibility:** cheap, since it needs one prompt variant on a stratified subset.

4. **RQ4 — Are conformal guarantees valid on AgentRewardBench's structure?**
   - **Question:** calibrate thresholds with (a) i.i.d. trajectory splits, (b) task-grouped splits and (c) leave-one-benchmark-out or leave-one-agent-out splits. Measure realized-risk violation rates over task resamples.
   - **Must cite and compare:**
     - Gan et al. 2026 (naive certificates violate the budget in 17.5% of resamples; TaskBoot);
     - Conformal Risk Control ([arXiv](https://arxiv.org/abs/2208.02814));
     - Argus (coverage degrades under shift) ([arXiv](https://arxiv.org/abs/2606.25760));
     - "Conformity Breaks Conformal Prediction" ([arXiv](https://arxiv.org/abs/2609.04445)).
   - **Why it fits:** this directly salvages the team's existing CRC code.

5. **RQ5 — Joint two-axis triage.**
   - **Question:** when outcome and side-effect decisions are made jointly ("accept only if success is confident AND no-side-effect is confident"), what coverage is lost relative to single-axis certification, and do the escalated sets overlap?
   - **Must cite and compare:**
     - ST-WebAgentBench's Completion-under-Policy, the closest metric to "success without violations" ([arXiv](https://arxiv.org/abs/2410.06703));
     - Gan et al. 2026;
     - UV (separate process and outcome scores).
   - **Status:** no prior joint certification was found.

6. **RQ6 — Do the escalated items coincide with human disagreement?**
   - **Question:** use CUAVerifierBench's multi-annotator Browserbase split (about 2 reviewers per task; human κ 0.53-0.57) and AgentRewardBench's 89.3% inter-annotator subset. Test whether escalations concentrate on items humans disagree about.
   - **Must cite and compare:** Rosset et al. 2026 ([HTML](https://arxiv.org/html/2604.06240); [HF card](https://huggingface.co/datasets/microsoft/CUAVerifierBench/blob/main/README.md)), Trust or Escalate, and AgentAuditor's Strict/Lenient ambiguity standards ([arXiv](https://arxiv.org/abs/2506.00641)).
   - **Feasibility:** running the team's verifier on 106-260 new trajectories is feasible in 3 days if the pipeline accepts screenshots and action logs. It would also be an out-of-distribution transfer test.

7. **RQ7 — Cost-coverage cascade.**
   - **Question:** a cheap judge decides first, a stronger judge handles the escalations, and humans take the rest. Measure human load at fixed α against a single frontier judge.
   - **Must cite and compare:**
     - Trust or Escalate (Cascaded Selective Evaluation);
     - Judge, Retrieve, or Abstain (two-threshold routing) ([arXiv](https://arxiv.org/abs/2608.17994));
     - Gan et al. (4B vs frontier at about 100× the cost);
     - Zhu et al. (inspection-load reporting).

8. **RQ8 — Escalation budgets for agent comparisons.**
   - **Question:** with a fixed human-label budget, does sending labels to the judge's uncertain items shrink the confidence interval of an agent-vs-agent success difference more than random paired sampling?
   - **Must cite and compare:** "Same Executions, Different Gaps" (paired labels plus regression) ([arXiv](https://arxiv.org/abs/2611.30190)), WebArena Verified (confidence-interval reporting) ([NeurIPS page](https://neurips.cc/virtual/2025/124576)), and the team's own paired, task-level confidence-interval analysis.

**Directions to avoid as headline contributions, because they are crowded in 2025-2026:**
- a new holistic or rubric judge for success (WebJudge, UV, AdaptRubric, SeekJudge, CRATE);
- training a GUI PRM or critic (Web-Shepherd, GUI-Shepherd, UI-Genie-RM, BBCritic, StainFlow, VisCritic);
- a new judge meta-benchmark (CUARewardBench, CUAVerifierBench, MobileJudgeBench, AJ-Bench).

Citations for all of these are under KQ1 and KQ2.

### Inferences
- **The strongest 3-day package is RQ4 + RQ1 + RQ3.**
  - First, re-validate the existing conformal thresholds with task-grouped calibration (Gan et al.'s concern).
  - Second, apply the same triage to the side-effect axis, which is genuinely open.
  - Third, add the cheap claim-blind ablation.
  - RQ2 is then the analysis section: does typing help? A negative answer is still publishable given Gan et al.'s finding on verbalized confidence.
- The project title's promise, a verifier that knows when it is unsure, can be kept honestly. Position it as "the first certified triage on the *side-effect* axis of web-agent trajectories, plus an audit of whether explanation-typed uncertainty adds information beyond scalar confidence". The success-axis version must be credited to Gan et al. (2026) and to Jung et al. (ICLR 2025).
- The team's null result on accuracy becomes supporting evidence instead of a failure. It replicates the 2026 finding that pipeline complexity rarely beats a strong single judge (MobileJudgeBench), which is precisely why selective decision-making, not accuracy, is the lever.

### Gaps
- Whether AgentRewardBench's side-effect labels are numerous enough for a meaningful α-controlled miss rate is unknown, because I did not obtain the positive counts. Check the dataset before committing to RQ1.
- I did not verify whether Gan et al. released code or per-trajectory judge scores. If they did, the team could compare directly on Web-A without re-implementing TaskBoot.
- The secondary-sourced items should be confirmed or dropped before the report is graded:
  - CUARewardBench's ICML numbers;
  - CUAStepBench's size;
  - OSWorld 2.0;
  - the COLM 2025 venue for AgentRewardBench;
  - the COLM 2026 venue for "Judge, Retrieve, or Abstain";
  - the arXiv:2601.05111 mapping.
