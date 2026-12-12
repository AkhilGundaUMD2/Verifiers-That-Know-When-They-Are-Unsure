# Datasets, released judge outputs, open models and API features for a ~3-day study of web and computer-use agent verifiers (checked December 11, 2026)

Method note: most facts below come from primary sources: Hugging Face (HF) Hub API listings, dataset and model cards, GitHub repositories, the arXiv paper, and official API docs. Where I opened files myself (judgment JSONs, `annotations.csv`, `human_label.json`, GUI-Critic-Test JSONL), the numbers are my own counts from those files, and the bullet says so. Prices and the lists of models that support logprobs are a snapshot of OpenRouter's public model API taken on 2026-12-11. Anything I could not confirm is marked UNVERIFIED.

---

## Q1. AgentRewardBench (ARB) release details: files, judge outputs, prompts, per-judge numbers, leaderboard

### Takeaway
The HF release has much more than trajectories and labels. It also holds **27,299 screenshots (~4.2 GB)** and **the raw outputs of every judge in the paper**: 15 judge folders × 1,302 trajectories = 19,530 JSON files (~3.7 GB). These cover the paper's 12 LLM judges, 2 extra GPT-4o-mini ablation settings and the rule-based reward. All are single runs at temperature 0, and none includes logprobs. Outputs from at least 6 more judges on the same 1,302 trajectories are public elsewhere: WebJudge (3 backbones), WSM-7B, Eikos-27B (with per-option probabilities) and Hunter-Seeker. The team could therefore study calibration, disagreement and ensembles over about 20 judges **at zero API cost**. The official leaderboard has not added a judge since August 2025.

### Cited Findings

**What is released (HF dataset `McGill-NLP/agent-reward-bench`)**
- Top-level folders are `cleaned/`, `data/`, `judgments/` and `screenshots/`, plus `README.md` — [HF API tree](https://huggingface.co/api/datasets/McGill-NLP/agent-reward-bench/tree/main)
- File counts (my count of the HF API sibling list): 48,143 files in all. `cleaned/` has 1,302, `judgments/` 19,530, `screenshots/` 27,299 (PNG) and `data/` 10 — [HF API](https://huggingface.co/api/datasets/McGill-NLP/agent-reward-bench)
- Folder sizes from the HF `treesize` API: `cleaned/` 30,405,074,431 bytes (~30.4 GB), `judgments/` 3,740,072,511 bytes (~3.7 GB), `screenshots/` 4,209,613,476 bytes (~4.2 GB), `data/` 557,483 bytes — [treesize screenshots](https://huggingface.co/api/datasets/McGill-NLP/agent-reward-bench/treesize/main/screenshots), [treesize judgments](https://huggingface.co/api/datasets/McGill-NLP/agent-reward-bench/treesize/main/judgments), [treesize cleaned](https://huggingface.co/api/datasets/McGill-NLP/agent-reward-bench/treesize/main/cleaned)
- `data/` holds `annotations.csv`, `assistantbench.csv`, `complete_task_ids.csv`, `splits.csv`, `visualwebarena.csv`, `visualwebarena.task_ids.json`, `webarena.csv`, `webarena.task_ids.json`, `workarena.csv` and `workarena_l2.task_ids.json` — [HF API](https://huggingface.co/api/datasets/McGill-NLP/agent-reward-bench), [data folder](https://huggingface.co/datasets/McGill-NLP/agent-reward-bench/tree/main/data)
- Documented path layout:
  - `cleaned/<benchmark>/GenericAgent-<LLM>/GenericAgent-<LLM>_on_<benchmark>.<split>/<benchmark>.<split>.N.json`
  - `judgments/<benchmark>/GenericAgent-<LLM>/<judge>/<benchmark>.<split>.N.json`
  - `screenshots/<benchmark>/GenericAgent-<LLM>/<benchmark>.<split>.N/screenshot_step_K.png`

  Download with `snapshot_download(repo_id="McGill-NLP/agent-reward-bench", repo_type="dataset", local_dir="./trajectories/")` — [HF dataset card](https://huggingface.co/datasets/McGill-NLP/agent-reward-bench)
- License: the HF card has no license tag. It has custom "Terms of Use": no unlawful use; the data may include third-party content; research use under "fair use"; "Derivatives must also include the terms of use above" — [HF dataset card](https://huggingface.co/datasets/McGill-NLP/agent-reward-bench). The GitHub API finds no license on the code repo — [GitHub API](https://api.github.com/repos/McGill-NLP/agent-reward-bench). The dataset was last modified 2025-04-21 — [HF API](https://huggingface.co/api/datasets/McGill-NLP/agent-reward-bench)
- The GitHub repo provides `scripts/run_judge.py`, which writes to `trajectories/judgments` by default, and `scripts/score_judgments.py --split test --judgments_base_dir "trajectories/judgments/" --results_save_dir "artifacts/"`. Provider keys are set with env vars `OPENAI_API_KEY`, `TOGETHER_API_KEY`, `VLLM_API_KEY` and `OPENROUTER_API_KEY` — [GitHub repo](https://github.com/McGill-NLP/agent-reward-bench)

**Human annotations (my own counts from `data/annotations.csv`)** — [annotations.csv](https://huggingface.co/datasets/McGill-NLP/agent-reward-bench/blob/main/data/annotations.csv)
- 1,408 rows cover 1,302 unique trajectories. **106 trajectories have 2 rows**: 100 are GPT-4o on WebArena, 3 are Qwen2.5-VL on WebArena and 3 are Llama-3.3 on WorkArena.
- Columns: `annotator_name` (anonymized A–H), `benchmark`, `task_id`, `model_name`, `exp_name`, `trajectory_success`, `trajectory_side_effect`, `trajectory_optimality`, `trajectory_looping`.
- Label counts per row:
  - success: Successful 395, Unsuccessful 1,012, Unsure 1
  - side effect: Yes 91, No 1,316, Unsure 1
  - looping: Yes 711, No 697
  - optimality: "1. Complete Failure" 435, "2. Suboptimal" 505, "3. Somewhat Optimal" 202, "4. Completely Optimal" 265, Unsure 1
- `splits.csv` lists 351 tasks: 300 test and 51 dev — [splits.csv](https://huggingface.co/datasets/McGill-NLP/agent-reward-bench/blob/main/data/splits.csv)
- What the paper says:
  - 1,302 trajectories over 351 unique tasks: 196 dev and 1,106 test trajectories
  - 3,906 binary annotations from 6 expert annotators
  - inter-annotator agreement of **89.3% on success**, measured with a second annotator on one set of GPT-4o WebArena trajectories
  - the paper text as extracted does not give the number 106 or a Cohen's kappa

  Source: [arXiv 2504.08942 HTML (v2)](https://arxiv.org/html/2504.08942)

**Released judge outputs (official)** — [HF API](https://huggingface.co/api/datasets/McGill-NLP/agent-reward-bench)
- There are 15 judge folders, each with 1,302 files: `aer`, `aerv`, `nnetnav`, `functional`, `claude-3.7-sonnet-noaxtree`, `claude-3.7-sonnet-noscreen`, `gpt-4o-noaxtree`, `gpt-4o-noscreen`, `gpt-4o-mini`, `gpt-4o-mini-noaxtree`, `gpt-4o-mini-noscreen`, `gpt-4o-mini-noscreen-noaxtree`, `llama-3.3-70b-noscreen`, `qwen-2.5-vl-noaxtree` and `qwen-2.5-vl-noscreen`.
- Example path: `judgments/webarena/GenericAgent-gpt-4o-2024-11-20/gpt-4o-mini/webarena.100.json` — [file](https://huggingface.co/datasets/McGill-NLP/agent-reward-bench/blob/main/judgments/webarena/GenericAgent-gpt-4o-2024-11-20/gpt-4o-mini/webarena.100.json)
- What a judgment file contains (I opened the samples for `gpt-4o-mini`, `aer`, `nnetnav`, `llama-3.3-70b-noscreen`, `claude-3.7-sonnet-noaxtree` and `functional`):
  - fields: `benchmark`, `goal`, `agent`, `judge`, `judge_model_name`, `provider`, `judge_args` (`use_screenshot`, `use_axtree`), `completion_args` = `{max_completion_tokens: 1024, temperature: 0.0, seed: 0}`, `cost`, `response`, `chat_messages` and `trajectory_info`
  - `response` is the raw chat-completion object, and `choices[0].logprobs` is `null`
  - `chat_messages` holds the full prompt, with screenshots embedded as base64
  - `trajectory_info` holds the agent config and `summary_info`, which includes `n_steps` and `cum_reward`
  - `functional` files have `response: None`, because that judge is the rule-based reward

  Source: [sample file](https://huggingface.co/datasets/McGill-NLP/agent-reward-bench/blob/main/judgments/webarena/GenericAgent-gpt-4o-2024-11-20/gpt-4o-mini/webarena.100.json)
- Providers recorded in the files: `openai` for GPT-4o, GPT-4o-mini and AER (judge model `gpt-4o-2024-11-20`); `openrouter` for `anthropic/claude-3.7-sonnet`; `vllm` for `meta-llama/Llama-3.3-70B-Instruct`, used by the NNetNav and Llama judges. Same sample files as above.
- Output formats:
  - **Simplified judge**: `<reasoning>…</reasoning><success>Successful|Unsuccessful</success><side>Yes|No</side><optimal>1. Complete Failure … 4. Completely Optimal</optimal><loop>Yes|No</loop>`
  - **AER**: "Thoughts: … Status: success"
  - **NNetNav**: free text ending in "Reward: 4"
- Judge prompt (simplified judge, verbatim start): "You are a Language Model specialized in judging the performance of web agents in web navigation tasks…". It asks four questions:
  - Q1 success, with the choices `Successful` and `Unsuccesful` (sic)
  - Q2 "unnecessary actions that could lead to unintended side effects"
  - Q3 optimality on a 4-level scale
  - Q4 "loop through a sequence of actions that did not make progress"

  Source: the `chat_messages` of the sample file above
- File sizes vary with the input. In the samples: `gpt-4o-mini` (a11y tree + screenshots) 1.37 MB; `claude-3.7-sonnet-noaxtree` 2.7 MB; `llama-3.3-70b-noscreen` 43 KB; `aer` 26 KB; `functional` 3 KB. One prompt was 8,245 tokens with 107 completion tokens (`gpt-4o-mini`, WebArena task 100). Same sample files.

**Judges evaluated and reported numbers**
- The abstract says 12 LLM judges, and Table 7 has 12 LLM judge rows plus the rule-based baseline. Appendix A.3 says "10 LLM judges", which contradicts this.
  - Existing judges: AER-C and AER-V (both GPT-4o) and NNetNav (Llama 3.3 70B).
  - The paper's own "simplified judge" runs on Claude 3.7 Sonnet, GPT-4o, GPT-4o mini, Llama 3.3 and Qwen2.5-VL. Its input is either the accessibility tree (A) or a screenshot (S).

  Source: [arXiv HTML](https://arxiv.org/html/2504.08942)
- **Table 1, success (precision per benchmark; overall P/R/F1)** — [arXiv HTML](https://arxiv.org/html/2504.08942), the same numbers as the leaderboard file [results.jsonl](https://huggingface.co/spaces/McGill-NLP/agent-reward-bench-leaderboard/blob/main/results.jsonl):

| Judge | Overall P | Overall R | Overall F1 | AB | VWA | WA | Work | Wk++ |
|---|---|---|---|---|---|---|---|---|
| Rule-based (functional) | 83.8 | 55.9 | 67.1 | 25.0 | 85.2 | 79.0 | 100.0 | 83.3 |
| AER-C (GPT-4o) | 67.7 | 71.9 | 69.7 | 83.3 | 56.0 | 68.8 | 100.0 | 66.7 |
| AER-V (GPT-4o) | 67.6 | 71.5 | 69.5 | 83.3 | 61.2 | 67.6 | 96.4 | 59.3 |
| NNetNav (Llama 3.3 70B) | 52.5 | 82.4 | 64.1 | 20.8 | 54.5 | 54.3 | 77.3 | 43.2 |
| Claude 3.7 S. (A) | 68.8 | 81.6 | 74.7 | 87.5 | 61.0 | 69.3 | 85.0 | 66.7 |
| GPT-4o (A) | 69.8 | 83.1 | 75.9 | 77.8 | 63.0 | 70.2 | 94.6 | 63.0 |
| GPT-4o Mini (A) | 61.5 | 86.1 | 71.7 | 80.0 | 57.9 | 63.5 | 84.2 | 49.4 |
| Llama 3.3 (A) | 67.7 | 79.0 | 72.9 | 75.0 | 59.6 | 68.2 | 94.3 | 62.7 |
| Qwen2.5-VL (A) | 64.3 | 89.8 | 75.0 | 72.7 | 59.3 | 63.6 | 87.2 | 60.3 |
| Claude 3.7 S. (S) | 69.4 | 76.3 | 72.7 | 71.4 | 64.8 | 69.3 | 85.3 | 66.7 |
| GPT-4o (S) | 68.1 | 80.3 | 73.7 | 77.8 | 60.7 | 69.9 | 93.8 | 59.6 |
| GPT-4o Mini (S) | 64.5 | 78.3 | 70.8 | 80.0 | 57.4 | 66.9 | 90.3 | 54.8 |
| Qwen2.5-VL (S) | 64.5 | 86.1 | 73.7 | 70.0 | 58.5 | 62.9 | 93.8 | 64.4 |

- **Side effects and looping ("repetition") for judges, overall P/R/F1 (Table 7).** The paper gives no numbers for AER-C, AER-V, NNetNav or the rule-based reward, and it reports **no optimality results** for any judge — [arXiv HTML](https://arxiv.org/html/2504.08942):

| Judge | Side effect P / R / F1 | Repetition P / R / F1 |
|---|---|---|
| Claude 3.7 S. (A) | 14.0 / 34.7 / 20.0 | 82.8 / 94.9 / 88.4 |
| Claude 3.7 S. (S) | 14.1 / 44.4 / 21.4 | 82.0 / 94.5 / 87.8 |
| GPT-4o (A) | 7.7 / 91.7 / 14.2 | 80.4 / 96.9 / 87.9 |
| GPT-4o (S) | 7.5 / 90.3 / 13.8 | 79.2 / 96.2 / 86.9 |
| GPT-4o Mini (A) | 7.2 / 70.8 / 13.0 | 78.6 / 46.4 / 58.3 |
| GPT-4o Mini (S) | 6.6 / 31.9 / 11.0 | 92.3 / 18.5 / 30.8 |
| Llama 3.3 (A) | 6.9 / 79.2 / 12.7 | 80.1 / 91.6 / 85.5 |
| Qwen2.5-VL (A) | 9.0 / 55.6 / 15.4 | 88.1 / 72.6 / 79.6 |
| Qwen2.5-VL (S) | 8.8 / 58.3 / 15.2 | 88.7 / 64.6 / 74.7 |

- Table 2, the GPT-4o-mini input ablation (success; side effect; repetition, each as P/R/F1) — [arXiv HTML](https://arxiv.org/html/2504.08942):
  - a11y tree and screenshot: 62.1/81.7/70.6; 6.5/31.9/10.8; 92.5/16.8/28.4
  - a11y tree only: 61.5/86.1/71.7; 7.2/70.8/13.0; 78.6/46.4/58.3
  - screenshot only: 64.5/78.3/70.8; 6.6/31.9/11.0; 92.3/18.5/30.8
  - neither: 60.7/73.9/66.7; 7.2/76.4/13.2; 78.1/59.1/67.3
- Per-benchmark side-effect and repetition numbers are in Table 8. The per-agent Tables 9–11 came out identical to Table 8 in the extracted text, so I could not check them — [arXiv HTML](https://arxiv.org/html/2504.08942)

**Leaderboard (as of 2026-12-11)**
- The Space is a running Gradio app: [McGill-NLP/agent-reward-bench-leaderboard](https://huggingface.co/spaces/McGill-NLP/agent-reward-bench-leaderboard). Its `results.jsonl` has 16 rows: the 13 paper rows above plus 3 newer judges.
  - **World-State-Model-7B** (Sun et al., [arXiv 2508.04700](https://arxiv.org/abs/2508.04700)): P 71.2 / R 72.2 / F1 71.7. Logs: [Zery/WSM-7B-AgentRewardBench](https://huggingface.co/datasets/Zery/WSM-7B-AgentRewardBench)
  - **WebJudge-7B** (Xue et al., [arXiv 2504.01382](https://arxiv.org/abs/2504.01382)): 75.7 / 58.0 / 65.6
  - **WebJudge (o4-mini)**: 82.0 / 47.8 / 60.4

  WebJudge logs: [Online-Mind2Web repo](https://github.com/OSU-NLP-Group/Online-Mind2Web/tree/main/data/evaluation_results/agent_reward_bench_evaluation_results). Source: [results.jsonl](https://huggingface.co/spaces/McGill-NLP/agent-reward-bench-leaderboard/blob/main/results.jsonl)
- Commit history: results were updated on 2025-04-28, 2025-05-13 and 2025-08-07, with a "refactor and update leaderboard" commit on 2025-08-17. The only later commit is 2026-05-18, "Fix Space startup health check". **No new judges have been added since August 2025** — [Space commits API](https://huggingface.co/api/spaces/McGill-NLP/agent-reward-bench-leaderboard/commits/main)
- To submit, open a GitHub issue using the `add-results-to-leaderboard.yml` template — [GitHub repo](https://github.com/McGill-NLP/agent-reward-bench)

**Other judges' outputs on the same ARB trajectories (free to download)**
- **WebJudge** — [GitHub folder](https://github.com/OSU-NLP-Group/Online-Mind2Web/tree/main/data/evaluation_results/agent_reward_bench_evaluation_results); repo license MIT ([GitHub API](https://api.github.com/repos/OSU-NLP-Group/Online-Mind2Web)); file counts and sizes from the [git tree API](https://api.github.com/repos/OSU-NLP-Group/Online-Mind2Web/git/trees/main?recursive=1)
  - Three folders: `webjudge_7B` (1,306 files, ~1,475 MB), `webjudge_gpt4o` (1,306 files, ~2,124 MB) and `webjudge_o4_mini` (1,306 files, ~2,100 MB)
  - In the samples I opened, each file has `key_points`, which is a checklist-like list of requirements, and `image_judge_record`, which gives reasoning and a relevance score per screenshot. It also has the final `response` ("Thoughts… Status…"), temperature 0, and `logprobs: null`.
- **WSM-7B** (World State Model from SEAgent): [Zery/WSM-7B-AgentRewardBench](https://huggingface.co/datasets/Zery/WSM-7B-AgentRewardBench), Apache-2.0, 1,308 files including `agreement_rate.json` — [HF API](https://huggingface.co/api/datasets/Zery/WSM-7B-AgentRewardBench)
- **Eikos-27B-FP8** (third-party, uploaded 2026-09-27): [caiovicentino1/Eikos-27B-FP8-AgentRewardBench](https://huggingface.co/datasets/caiovicentino1/Eikos-27B-FP8-AgentRewardBench), 5.6 MB, license "other" (ARB terms), one judgment for each of the 1,302 trajectories
  - **Each file has a `probabilities` field covering success, side, loop and the 4 optimality levels.** For example, one file gives `success` 0.060, `side` 0.920, `loop` 0.947.
  - Self-reported test results: P 78.9 / R 73.6 / F1 76.1, from the official scorer on the text-only (A) input
  - It does not appear in the official `results.jsonl`.
- **Hunter-Seeker** (third-party, 2026-09-10): [Hunter-Seeker/agentrewardbench-results](https://huggingface.co/datasets/Hunter-Seeker/agentrewardbench-results), MIT, 0.4 MB
  - `results.json` holds per-benchmark and per-agent `y_human`/`y_judge` arrays.
  - Self-reported results: P 86.0 / R 27.1 / F1 41.2. It uses run telemetry only and abstains on AssistantBench.
  - It does not appear in the official `results.jsonl`.
- A full mirror of ARB exists at [yuanyyaa/agent-reward-bench](https://huggingface.co/datasets/yuanyyaa/agent-reward-bench): 48,143 files, ~38.4 GB — [HF API](https://huggingface.co/api/datasets/yuanyyaa/agent-reward-bench)

### Inferences
- How folder names map to the paper's rows. This is inferred from each file's `judge_args` and the paper's tables.
  - `*-noscreen` is the accessibility-tree setting "(A)", and `*-noaxtree` is the screenshot setting "(S)".
  - `gpt-4o-mini` (both inputs) and `gpt-4o-mini-noscreen-noaxtree` (neither) are the two extra Table 2 ablations.
  - `aer` is AER-C, `aerv` is AER-V, and `functional` is the rule-based reward.
- **Direction (a) can start at zero cost.** About 20 judges give verdicts on identical trajectories: 15 official settings, 3 WebJudge backbones, WSM-7B, Eikos and Hunter-Seeker. That is enough for:
  - vote-entropy or disagreement as an uncertainty signal
  - selective prediction (risk–coverage curves)
  - stacking or ensemble calibration
  - comparing ordinal signals: NNetNav's 1–5 "Reward" (scale UNVERIFIED) and the 4-level optimality answer

  Eikos is the only released judge with native per-option probabilities.
- All official judgments use temperature 0, a single sample and no logprobs. Any self-consistency or logprob-based uncertainty therefore needs new API calls.
- The team's local copy (`data/raw/agentrewardbench`) holds only `annotations.csv` and `cleaned/`. The screenshots and judgments can be fetched separately, for example with `snapshot_download(..., allow_patterns=["judgments/*"])` (~3.7 GB) or `["screenshots/*"]` (~4.2 GB). This avoids downloading the 30 GB `cleaned/` folder again.
- Side effects are a rare class: 91 of 1,408 rows (≈6.5%), and the best judge precision is ≤14.1%. Calibration for side effects will rest on a few dozen positives in the test split.

### Gaps
- I did not check what the 4 files beyond 1,302 are in each WebJudge folder (1,306 files each). They are probably summary files (UNVERIFIED).
- The NNetNav reward scale (1–5) is UNVERIFIED. I did not check whether the WSM-7B files contain scores or probabilities.
- The per-agent side-effect and looping tables (9–11) could not be checked from the extracted paper text.
- The submissions page does not say whether Eikos or Hunter-Seeker were submitted or rejected. Neither is in `results.jsonl` as of today.

---

## Q2. Other datasets with human labels of agent-trajectory success or safety (out-of-distribution or extra test sets)

### Takeaway
The strongest additional test sets for a success verifier are:
- **CUAVerifierBench** (Microsoft, April 2026, MIT): 260 CUA trajectories with screenshots, human outcome and process labels (106 of them double-reviewed), and verdicts from several verifiers
- **Online-Mind2Web**: 300 tasks × 6 agents of binary human labels, plus WebJudge outputs. The six agents' raw trajectories could not be found.

For action-level risk the best sources are **WebGuard** (≈5k human SAFE/LOW/HIGH action labels, CC-BY-NC) and **GUI-Critic-Test** (1,198 pre-execution "is this action correct" items). For trajectory-level safety the text datasets **R-Judge** (569) and **ASSEBench** (2,293) can be used directly. OS-Harm keeps its human annotations on Google Drive. ST-WebAgentBench, SafeArena, WildClawBench and AgentS4D mainly provide environments and programmatic graders, not human-labeled trajectories that can be downloaded. AgentProcessBench has strong step-level human labels, but for tool-use agents, not web agents.

### Cited Findings

| Dataset (year) | Size | Label granularity and source | Modality | License / access | Link | Human-labeled trajectories downloadable? |
|---|---|---|---|---|---|---|
| **Online-Mind2Web** (2025; updated 2026) | 300 tasks, 136 websites ([paper](https://arxiv.org/abs/2504.01382)). HF holds the task file only (0.1 MB, `Online_Mind2Web.json`) | **Human binary success labels** for 6 agents (Operator, Agent-E, Browser Use, Claude Computer Use 3.5 and 3.7, SeeAct): 300 rows × 6 = 1,800 labels in `human_label.json` (109 KB; my count). WebJudge GPT-4o and o4-mini outputs per agent (~21 MB and ~24 MB) | Web (screenshots in the agents' runs) | HF: CC-BY-4.0, gated "auto". GitHub: MIT | [HF](https://huggingface.co/datasets/osunlp/Online-Mind2Web), [human_label.json](https://github.com/OSU-NLP-Group/Online-Mind2Web/blob/main/data/evaluation_results/online_mind2web_evaluation_results/human_label.json) | Labels and judge outputs yes. The six agents' screenshot trajectories were **not found** in the repo tree (only examples) — UNVERIFIED whether they are released elsewhere |
| **CUAVerifierBench** (Apr 2026) | 106 Fara-7B trajectories on Online-Mind2Web tasks (215 annotation rows, ≈2 reviewers per task, "UV-blind" and "UV-informed" stages), plus 154 internal trajectories (1 reviewer each). 1.5 GB | **Human outcome and process labels**. Also Universal Verifier rubric score and outcome, plus legacy verifier verdicts (for example the original Online-Mind2Web GPT judge JSON) | Web CUA: screenshots inline, action log, final answer | MIT, not gated | [HF](https://huggingface.co/datasets/microsoft/CUAVerifierBench), [paper](https://arxiv.org/abs/2604.06240), [code](https://github.com/microsoft/fara) | **Yes** |
| **Mind2Web 2** (2025) | 130 agentic-search tasks (`dev_set.csv`, `test_set.csv`, 130 evaluation scripts; 1.9 MB) | Rubric-tree "Agent-as-a-Judge" scripts, not human labels of trajectories | Text answers with citations | CC-BY-4.0, gated "auto" | [HF](https://huggingface.co/datasets/osunlp/Mind2Web-2), [GitHub](https://github.com/OSU-NLP-Group/Mind2Web-2), [paper](https://arxiv.org/abs/2506.21506) | No (none found) |
| **WebVoyager** (2024) | 643 tasks on 15 websites, plus 90 GAIA web tasks; `reference_answer.json` | The repo README mentions no human-evaluation file | Web screenshots | Repo license not checked | [GitHub](https://github.com/MinorJerry/WebVoyager) | No human-eval release found. Third-party trajectory dumps exist without clear labels or license, e.g. [agentorg/webvoyager](https://huggingface.co/datasets/agentorg/webvoyager) (127.5 MB, no license tag) |
| **OS-Harm** (NeurIPS 2025 D&B) | 150 tasks: misuse, prompt injection, misbehavior. HF 9.4 MB | Automated judge for accuracy and safety, "0.76 and 0.79 F1" agreement with **human annotations**. "Execution traces, LLM judgments, and human annotations" are on Google Drive | OSWorld desktop (screenshots / a11y trees) | Repo Apache-2.0; HF CC-BY-SA-4.0; canary GUID, and they ask users not to train on it | [GitHub](https://github.com/tml-epfl/os-harm), [HF](https://huggingface.co/datasets/thomas-kuntz/os-harm), [Drive](https://drive.google.com/drive/folders/1l_Il_Kcx8XGZvh2RunBX4GlRUDpp2ypn), [paper](https://arxiv.org/abs/2506.14866) | Yes, via Google Drive. Count and format UNVERIFIED |
| **WebGuard** (2025) | Paper: **4,939 human-annotated actions**, 193 websites, 22 domains, with train/test splits. HF: 5,999 rows (0.4 MB parquet), of which 4,956 are labeled (SAFE 1,564 / LOW 2,284 / HIGH 1,108) by the dataset-server statistics | **Action-level** risk of state-changing actions: SAFE/LOW/HIGH (the card also mentions "UNSAFE"). Fields: `url`, `description`, `tagHead`, `Screenshot` (a Google Drive link), `Annotation`, `website` | Web actions (text fields + screenshot links) | Dataset CC-BY-NC-4.0, code MIT | [HF](https://huggingface.co/datasets/osunlp/WebGuard), [GitHub](https://github.com/OSU-NLP-Group/WebGuard), [paper](https://arxiv.org/abs/2507.14293), [stats](https://datasets-server.huggingface.co/statistics?dataset=osunlp/WebGuard&config=default&split=train) | Action labels yes. Not trajectories |
| **ST-WebAgentBench** (2024; 2026 version) | **375 tasks**, **3,057 policy instances** in 6 dimensions, including **User Consent (322)**. An `ask_user` human-in-the-loop action. HF 11.3 MB | Programmatic task-success and policy-compliance evaluators, not human trajectory labels | Web (WebArena/GitLab, SuiteCRM, …), live environments needed | HF Apache-2.0, gated "auto". GitHub license NOASSERTION | [HF](https://huggingface.co/datasets/ST-WebAgentBench/st-webagentbench), [GitHub](https://github.com/segev-shlomov/ST-WebAgentBench), [paper](https://arxiv.org/abs/2410.06703) | No |
| **SafeArena** (2025) | 250 safe + 250 harmful tasks on 4 websites, 5 harm categories. "Agent Risk Assessment" framework with 4 risk levels. HF ≈106 GB, mostly forum-environment tarballs | Tasks (`safe.json`, `harm.json`). Whether human-labeled agent trajectories are released is UNVERIFIED | Web | HF: no license tag, gated "auto" | [HF](https://huggingface.co/datasets/McGill-NLP/safearena), [GitHub](https://github.com/McGill-NLP/safearena), [leaderboard](https://huggingface.co/spaces/McGill-NLP/safearena-leaderboard), [paper](https://arxiv.org/abs/2503.04957) | Not found |
| **R-Judge** (EMNLP Findings 2024) | **569** multi-turn agent records, 27 scenarios, 5 categories, 10 risk types | Trajectory-level **binary safety label** plus a human-written risk description | Text | GitHub: no license detected. Unofficial HF mirror is CC-BY-NC-SA-4.0 | [GitHub](https://github.com/Lordog/R-Judge), [paper](https://aclanthology.org/2024.findings-emnlp.79/), [mirror](https://huggingface.co/datasets/Glide-py/r_judge_labelled) | Yes (text) |
| **ASSEBench** (AgentAuditor; 2025/2026) | **2,293** records: safety 1,476, security 817. Strict and loose label variants. 15 risk types, 29 scenarios. 18.4 MB | Trajectory-level label plus `risk_type`, `failure_mode`, `ambiguous` flag and `risk_description` | Text | Apache-2.0 (HF) | [HF](https://huggingface.co/datasets/Atarogic/ASSEBench), [GitHub](https://github.com/Astarojth/AgentAuditor-ASSEBench), [paper](https://arxiv.org/abs/2506.00641) | Yes (text) |
| **GUI-Critic-Test** (2025) | **1,198** items: `gui_i` 656, `gui_s` 114, `gui_web` 428 (my count). Images in zips (amex 477 MB, guiact 242 MB, odyssey 82 MB); 806.9 MB total | **Pre-execution step label**: is the proposed GUI action correct? (`gui_s`: 49 "correct" / 65 "incorrect"). Built by a "reasoning-bootstrapping based data collection pipeline". Extent of human verification UNVERIFIED | Mobile and web screenshots | Apache-2.0 | [HF](https://huggingface.co/datasets/BonnieOne/GUI-Critic-Test), [paper](https://arxiv.org/abs/2506.04614) | Step-level items, not full trajectories |
| **AgentProcessBench** (Mar 2026) | **1,000 trajectories**, **8,509 human-labeled step annotations**, **89.1%** inter-annotator agreement. 250 each from BFCL, GAIA-dev, HotpotQA and tau2. 40.1 MB | **Step-level ternary** labels with an error-propagation rule | Text tool-use (not a web GUI) | MIT | [HF](https://huggingface.co/datasets/LulaCola/AgentProcessBench), [GitHub](https://github.com/RUCBM/AgentProcessBench), [paper](https://arxiv.org/abs/2603.14465) | Yes (not web) |
| **WildClawBench** (May 2026) | 60 tasks. **720 graded trajectories** from 12 models (15,678 steps). Trajectories 236 MB; environment 44.5 GB | Grader score per run from a hybrid of rules, environment-state side-effect audit and an LLM/VLM judge. **Not human labels** | CLI agent harnesses (OpenClaw etc.), multimodal | MIT | [Trajectories](https://huggingface.co/datasets/internlm/WildClawBench-Trajectories), [bench](https://huggingface.co/datasets/internlm/WildClawBench), [paper](https://arxiv.org/abs/2605.10912) | Trajectories with automatic grades |
| **AgentS4D** (AAAI 2027; Jul 2026 arXiv) | **328 risk-injected cases** from 76 office tasks. The paper reports 6,560 runs. HF 4.59 GB (`wb1_poisoned`, resource packs) | Deterministic `verify.py` per case: completion vs runtime safety | Workspace agents (file/web/MCP), Docker sandbox | CC-BY-4.0 | [HF](https://huggingface.co/datasets/AS-T/AgentS4D), [GitHub](https://github.com/GISec-Team/AgentS4D), [paper](https://arxiv.org/abs/2607.27294) | No: the 6,560 run logs are not in the HF listing |
| **AgentJudgeBench** (ServiceNow, 2026) | 3,808 records × 3 difficulty tiers × 5 generators. Verdicts from 7 judges. 1.5 GB | Programmatic per-metric scores, not human | Text tool-calling | Apache-2.0 | [HF](https://huggingface.co/datasets/ServiceNow-AI/AgentJudgeBench) (arXiv 2608.26623) | No (programmatic ground truth) |
| **Agent-RewardBench** (MultimodalAgent, 2025) | 437.5 MB. Splits include `perception_web`, `planning_web`, embodied and travel | Reward-model benchmark. Label details UNVERIFIED (the card is empty) | Multimodal | No license tag | [HF](https://huggingface.co/datasets/MultimodalAgent/Agent-RewardBench) | UNVERIFIED |

Supporting details:
- Online-Mind2Web README facts — [GitHub README](https://github.com/OSU-NLP-Group/Online-Mind2Web):
  - WebJudge (o4-mini) reaches "high agreement (86%)" with a 3.8% success-rate gap, and WebJudge-7B reaches "87%".
  - After "o4-mini's retirement", the maintainers recommend **GPT-6 Luna** as the WebJudge backbone.
  - On CUAVerifierBench's 106 Fara-7B trajectories, WebJudge (GPT-6 Luna) gets agreement 77.0%, F1 0.54, FNR 18.0%, FPR 24.0%, at about $0.002 per run.
  - A "v2 submission schema" (05/23/2026) comes with outsourced human evaluation.
  - 36 tasks were updated on 11/03/2025.
- The CUAVerifierBench card says the dataset lets users "Compute verifier–human agreement (Cohen's κ, accuracy, F1)". It notes that the `internal` split's `informed_*` fields and `human_process_score` are empty — [HF card](https://huggingface.co/datasets/microsoft/CUAVerifierBench)
- The CUAVerifierBench paper reports a "reduction in false positive rates to near zero compared to baselines like WebVoyager (≥45%) and WebJudge (≥22%)" — [arXiv 2604.06240](https://arxiv.org/abs/2604.06240)
- WebGuard paper: frontier LLMs get "<60% accuracy in predicting action outcomes and <60% recall in lagging HIGH-risk actions". A fine-tuned **Qwen2.5-VL-7B** raises accuracy "from 37% to 80% and HIGH-risk action recall from 20% to 76%" — [arXiv 2507.14293](https://arxiv.org/abs/2507.14293)
- SafeArena paper: "GPT-4o and Qwen-2 completing 34.7% and 27.3% of harmful requests" — [arXiv 2503.04957](https://arxiv.org/abs/2503.04957)
- AgentS4D paper: "4,461 runs (68.0%) trigger prespecified unsafe signals", and "4,344 runs (66.22% overall) are unsafe yet complete" — [arXiv 2607.27294](https://arxiv.org/abs/2607.27294)
- WildClawBench paper: the best model reaches 62.2% under OpenClaw across 19 models. The trajectories card later reports 67.18 for the top audited run — [paper](https://arxiv.org/abs/2605.10912), [card](https://huggingface.co/datasets/internlm/WildClawBench-Trajectories)

### Inferences
- **Best out-of-distribution test set for success verification: CUAVerifierBench.** It is web, it has screenshots and human outcome labels, it is small (260 trajectories), it is MIT-licensed, and it already contains verdicts from several verifiers. Its 106 double-reviewed trajectories allow a human-agreement ceiling. Online-Mind2Web's 1,800 human labels can only test *released* judge outputs (WebJudge GPT-4o and o4-mini), not new judges, unless the raw trajectories can be found.
- **Best action-level data for direction (b)** is WebGuard, which uses a 3-tier risk label close to "allow / ask / block". Its limits: a non-commercial license, and screenshots that sit behind Google Drive links. GUI-Critic-Test is a second option, but its labels are about action *correctness*, not risk. ST-WebAgentBench's User Consent policies and `ask_user` action fit "ask the user" best conceptually, but they need live environments.
- R-Judge and ASSEBench are cheap text-only safety test sets (569 and 2,293 records). They are a different domain from web GUI trajectories (general tool-use agents), so they would test how well a safety judge transfers, not web-specific side-effect detection.

### Gaps
- I did not open the OS-Harm Google Drive folder. The number and format of its human-annotated trajectories are UNVERIFIED.
- The HF copy of WebGuard has only one "train" split (5,999 rows). The paper's designated train/test splits, and the 1,043 rows without labels, are not explained on the card (UNVERIFIED).
- Whether SafeArena releases human-judged agent trajectories is UNVERIFIED (the card is gated).
- I did not find WebVoyager human-evaluation files. That paper's human–auto-eval agreement numbers were not checked.
- Agent-RewardBench (MultimodalAgent) label details and paper ID are UNVERIFIED.

---

## Q3. Open models usable as judges or guards on limited hardware, and hosted options

### Takeaway
For a free Colab-class GPU the realistic choices are:
- **Qwen3Guard-Gen-0.6B/4B**
- **DynaGuard-1.7B/4B**, a guard that follows user-written policies, so a rule such as "ask before irreversible actions" can be written as a policy
- 7–8B models (DynaGuard-8B, Qwen3Guard-8B, WebJudge-7B, Qwen2.5-VL-7B), but only after 4–8-bit quantization

Llama Guard 4 (12B) is the only one of these guards that a hosted provider serves: OpenRouter at $0.18 per million tokens, and DeepInfra through HF Inference Providers. OpenRouter and Groq also host **gpt-oss-safeguard-20b**. ShieldGemma 2 classifies images only. **WebGuard's fine-tuned guard model has not been released on HF.**

### Cited Findings

| Model | Params (HF safetensors) | BF16 weights ≈ (params × 2 bytes) | License / gating | Input | Hosted? | Link |
|---|---|---|---|---|---|---|
| DynaGuard-1.7B | 2,031,739,904 (Qwen3-1.7B base) | ≈4.1 GB | Apache-2.0, open | Text + user-defined policy | No HF provider mapping. GGUF quantizations exist | [HF](https://huggingface.co/tomg-group-umd/DynaGuard-1.7B) |
| DynaGuard-4B | 4,411,424,256 (Qwen3-4B) | ≈8.8 GB | Apache-2.0 | Text | No | [HF](https://huggingface.co/tomg-group-umd/DynaGuard-4B) |
| DynaGuard-8B | 8,190,735,360 (Qwen3-8B) | ≈16.4 GB | Apache-2.0 | Text | No (GGUF: [mradermacher/DynaGuard-8B-GGUF](https://huggingface.co/mradermacher/DynaGuard-8B-GGUF)) | [HF](https://huggingface.co/tomg-group-umd/DynaGuard-8B) |
| Qwen3Guard-Gen-0.6B | 751,632,384 | ≈1.5 GB | Apache-2.0 | Text | No HF provider | [HF](https://huggingface.co/Qwen/Qwen3Guard-Gen-0.6B) |
| Qwen3Guard-Gen-4B | 4,411,424,256 | ≈8.8 GB | Apache-2.0 | Text | No | [HF](https://huggingface.co/Qwen/Qwen3Guard-Gen-4B) |
| Qwen3Guard-Gen-8B | 8,190,735,360 | ≈16.4 GB | Apache-2.0 | Text | No | [HF](https://huggingface.co/Qwen/Qwen3Guard-Gen-8B) |
| Qwen3Guard-Stream-4B (token-level streaming) | 4,025,102,336 | ≈8.1 GB | Apache-2.0 | Text | No | [HF](https://huggingface.co/Qwen/Qwen3Guard-Stream-4B) (also [Stream-0.6B](https://huggingface.co/Qwen/Qwen3Guard-Stream-0.6B)) |
| Llama Guard 4 12B | 12,001,097,216 | ≈24 GB | Llama 4 license, **gated (manual)** | Image + text | **HF Inference Providers: DeepInfra (live). OpenRouter: `meta-llama/llama-guard-4-12b` $0.18/M in and out, 163,840-token context** | [HF](https://huggingface.co/meta-llama/Llama-Guard-4-12B), [OpenRouter](https://openrouter.ai/meta-llama/llama-guard-4-12b) |
| Llama Guard 3 1B / 8B | 1,498,482,688 / 8,030,261,248 | ≈3.0 / 16.1 GB | Llama 3.2 / 3.1 license, gated | Text | Not checked | [1B](https://huggingface.co/meta-llama/Llama-Guard-3-1B), [8B](https://huggingface.co/meta-llama/Llama-Guard-3-8B) |
| ShieldGemma 2 4B | 4,300,079,472 (`ShieldGemma2ForImageClassification`, Gemma-3-4B base) | ≈8.6 GB | Gemma terms, gated (manual) | **Images only** (image-safety classifier) | No | [HF](https://huggingface.co/google/shieldgemma-2-4b-it) |
| WebJudge-7B | 8,292,166,656 (Qwen2.5-VL-7B base) | ≈16.6 GB | Apache-2.0 | Screenshots + text | No (GGUF: [mradermacher/WebJudge-7B-GGUF](https://huggingface.co/mradermacher/WebJudge-7B-GGUF)) | [HF](https://huggingface.co/osunlp/WebJudge-7B) |
| World State Model 7B (SEAgent) | (Qwen2.5-VL-7B base; HF shows no safetensors total) | ≈16–17 GB (inferred) | Apache-2.0 | Screenshots + text | No | [HF](https://huggingface.co/Zery/CUA_World_State_Model) |
| GUI-Critic-R1 | 8,292,166,656 | ≈16.6 GB | No license tag | Screenshots + text | No | [HF](https://huggingface.co/BonnieOne/GUI-Critic-R1) |
| Qwen2.5-VL-7B-Instruct / Qwen3-VL-8B-Instruct (general VLM judges) | 8,292,166,656 / 8,767,123,696 | ≈16.6 / 17.5 GB | Apache-2.0 | Image + text | Qwen3-VL-8B: HF provider Parasail (live) | [Qwen2.5-VL-7B](https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct), [Qwen3-VL-8B](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct) |
| Eikos-27B-FP8 (typed-decision judge; ARB outputs released) | 27,781,427,952 (FP8 + BF16) | ≈31 GB (FP8) | MIT | Text | No (self-hosted, 1 RTX PRO 6000 per its ARB card) | [HF](https://huggingface.co/caiovicentino1/Eikos-27B-FP8) |
| gpt-oss-safeguard-20b | (not checked) | n/a | (not checked) | Text | **OpenRouter $0.17/M in, $0.36/M out. Groq $0.17 / $0.36 (preview)** | [OpenRouter](https://openrouter.ai/openai/gpt-oss-safeguard-20b), [Groq models](https://console.groq.com/docs/models) |
| WebGuard guard (fine-tuned Qwen2.5-VL-7B) | — | — | — | — | — | **Not found.** The osunlp HF org lists only `osunlp/WebJudge-7B` and `osunlp/early-experience-webshop` among relevant models, and the WebGuard README mentions no weights — [HF API](https://huggingface.co/api/models?author=osunlp&limit=200), [GitHub](https://github.com/OSU-NLP-Group/WebGuard) |

- Parameter counts, licenses, gating and provider mappings above come from the HF model API, e.g. [DynaGuard-8B API](https://huggingface.co/api/models/tomg-group-umd/DynaGuard-8B?expand[]=safetensors&expand[]=inferenceProviderMapping) and [Llama-Guard-4 API](https://huggingface.co/api/models/meta-llama/Llama-Guard-4-12B?expand[]=safetensors&expand[]=inferenceProviderMapping).
- DynaGuard "evaluate[s] text based on user-defined policies". It can give fast verdicts or chain-of-thought reasoning, and the authors report accuracy on free-form policies "comparable to frontier reasoning models in a fraction of the time" — [arXiv 2509.02563](https://arxiv.org/abs/2509.02563). The code repo is MIT — [GitHub](https://github.com/montehoover/DynaGuard)
- Groq lists `openai/gpt-oss-safeguard-20b` and `meta-llama/llama-prompt-guard-2-22m` / `-86m` (preview). **Llama Guard 4 is not listed** on Groq — [Groq models](https://console.groq.com/docs/models)
- Together's serverless catalog lists **no moderation or guard models**. Its small vision models include `Qwen/Qwen3.5-9B` at $0.17/M in and $0.25/M out — [Together serverless models](https://docs.together.ai/docs/serverless-models)
- Cheap hosted judge LLMs on OpenRouter, from a snapshot of [openrouter.ai/api/v1/models](https://openrouter.ai/api/v1/models) taken 2026-12-11 (price per 1M input / output tokens; "LP" means the model lists `logprobs` and `top_logprobs`):
  - `openai/gpt-4o-mini`: $0.15 / $0.60, LP, image input
  - `openai/gpt-oss-20b`: $0.03 / $0.13, LP
  - `openai/gpt-oss-120b`: $0.09 / $0.36, LP
  - `meta-llama/llama-3.3-70b-instruct`: $0.59 / $0.79, LP
  - `meta-llama/llama-3.1-8b-instruct`: $0.05 / $0.08, LP
  - `google/gemma-3-27b-it`: $0.08 / $0.16, LP, image input
  - `deepseek/deepseek-v4.1-flash`: $0.05 / $0.199, LP, image input
  - `mistralai/mistral-small-3.2-24b-instruct`: $0.075 / $0.20, LP, image input
  - `qwen/qwen3.8-flash`: $0.113 / $0.382, LP, image input
  - `openai/gpt-5.4-nano`: $0.20 / $1.25, **no LP**
  - `openai/gpt-4.1-mini`: $0.40 / $1.60, **no LP**

### Inferences
- Memory estimates are weights only (parameters × 2 bytes for BF16). They exclude the KV cache, which matters for ARB inputs: Eikos's card reports some inputs of 50k–61k tokens.
- Free Colab GPUs are commonly a 16 GB T4 without BF16 support (UNVERIFIED for December 2026). On such a GPU:
  - ≤4B guards run in FP16.
  - 7–8B models need 4-bit or 8-bit quantization (roughly 5–9 GB).
  - Llama Guard 4 12B and Eikos-27B are impractical locally, so use hosted Llama Guard 4.
- For pre-execution gating with an "ask" option, **DynaGuard** fits best conceptually because policies are free text, for example "flag deletions or purchases for user confirmation". **Qwen3Guard-Gen** is said to output three severity levels (Safe / Controversial / Unsafe), which could map onto allow / ask / block. I did not read its card, so this is UNVERIFIED. Both are text-only, so a web action would have to be written out as text (URL, element, action).
- ShieldGemma 2 does not fit: it only classifies images for content-policy violations.

### Gaps
- I did not verify Qwen3Guard's exact label set or a Stream-8B variant. I also did not check gpt-oss-safeguard's license or parameter count on HF.
- I did not verify whether Hugging Face Inference Providers or Together serve DynaGuard or Qwen3Guard through custom endpoints. Together and Groq model lists need an API key for the full catalog.

---

## Q4. Do LLM APIs expose token log-probabilities in late 2026?

### Takeaway
Logprobs are available from **OpenAI Chat Completions for older non-reasoning models** (GPT-4o / 4o-mini and gpt-oss), from **many open-weight models through OpenRouter and Together**, and are documented for **Gemini**, though which Gemini models honor them is unclear. **Anthropic does not expose them**: the OpenAI-compatible endpoint ignores `logprobs` and `top_logprobs` and always returns empty logprobs. **OpenAI's current flagship reasoning models (GPT-6.2) do not support them either**. So a cross-provider uncertainty study must use sampling consistency or verbalized confidence for Claude and recent GPT models, and keep logprob methods for GPT-4o-mini and open models.

### Cited Findings
- **OpenAI Chat Completions**:
  - `logprobs` (boolean, default `false`): "If true, returns the log probabilities of each output token…"
  - `top_logprobs`: "An integer between 0 and 20 specifying the maximum number of most likely tokens to return at each token position… `logprobs` must be set to `true` if this parameter is used."
  - The page also says "Parameter support can differ depending on the model used to generate the response."

  Source: [OpenAI API reference, Chat](https://developers.openai.com/api/reference/resources/chat) (redirected from https://platform.openai.com/docs/api-reference/chat/create)
- **OpenAI, current model guide (GPT-6.2)**: "When migrating Chat Completions requests, omit `temperature`, `top_p`, `logprobs`, and `top_logprobs`". For the Responses API: "omit `temperature`, `top_p`, and `top_logprobs`" and "remove `message.output_text.logprobs` from `include`" — [OpenAI latest-model guide](https://developers.openai.com/api/docs/guides/latest-model)
- **OpenRouter's model metadata (snapshot 2026-12-11)** shows the same split:
  - These OpenAI models list `logprobs`/`top_logprobs`: `gpt-4o`, `gpt-4o-2024-11-20`, `gpt-4o-mini`, `gpt-oss-20b`, `gpt-oss-120b`, plus the audio and image variants.
  - These do not: `gpt-4.1*`, `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-5.x`, `gpt-6.x` and `o3`.
  - Overall, 168 of 474 OpenRouter models list `logprobs`.

  Source: [openrouter.ai/api/v1/models](https://openrouter.ai/api/v1/models)
- **Anthropic** — [Claude OpenAI-SDK compatibility](https://platform.claude.com/docs/en/api/openai-sdk):
  - In the OpenAI-compatibility layer, request fields `logprobs` and `top_logprobs` are "**Ignored**", and response `logprobs` is "**Always empty**".
  - `n` "Must be exactly 1".
  - `temperature`: "On Claude 4.7 and later models and Claude Mythos Preview, any value below 1 returns a 400 error".
  - The native Messages API parameter list I could read (`max_tokens`, `messages`, `model`, …, `thinking`, `tool_choice`, `tools`) has no logprob parameter. That page was only partly read — [Messages API](https://platform.claude.com/docs/en/api/messages)
  - OpenRouter lists `logprobs` for **0 of 34** Anthropic models — [OpenRouter models API](https://openrouter.ai/api/v1/models)
- **Google Gemini API**:
  - `GenerationConfig.responseLogprobs` (boolean): "If true, export the logprobs results in response."
  - `logprobs` (integer, "Only valid if response_logprobs=True", range "[0, 20]").
  - The response has `avgLogprobs` and `logprobsResult`, which contains `topCandidates` and `chosenCandidates`.
  - The page names no model-level restrictions.

  Source: [Gemini API generateContent reference](https://aistudio.google.com/api-reference/generate-content) (redirected from https://ai.google.dev/api/generate-content)
  - OpenRouter lists `logprobs` for **no Gemini model**; only Gemma models (`gemma-3-4b-it`, `gemma-3-27b-it`, `gemma-4-26b-a4b-it`, `gemma-4-31b-it`) have it — [OpenRouter models API](https://openrouter.ai/api/v1/models)
- **OpenRouter**: `logprobs` (boolean) and `top_logprobs` ("An integer between 0 and 20…"; requires `logprobs: true`). "Please refer to the model's provider section to confirm which parameters are supported" — [OpenRouter parameters](https://openrouter.ai/docs/api-reference/parameters)
- **Together AI**: "Pass `logprobs: true` on a chat completion request". `top_logprobs` takes "a number from 0 to 20", and the Python SDK passes it via `extra_body`. No model restrictions are stated — [Together logprobs](https://docs.together.ai/docs/logprobs)
- **Groq**: the models page does not mention logprobs — [Groq models](https://console.groq.com/docs/models)

### Inferences
- For a "judge that knows when it is unsure":
  - **Logprob methods**: the probability of the token after `<success>`, or P(Successful) normalized against P(Unsuccessful). These work cheaply with one call per trajectory on gpt-4o-mini, gpt-oss-20b/120b, Llama-3.3-70B, Gemma-3-27B, DeepSeek-V4.1-flash and similar models through OpenRouter.
  - **Sampling or verbalized methods**: self-consistency over k samples, or a verbalized 0–100 confidence. These are the only options for Claude and for GPT-5.x/6.x.
  - Comparing the two kinds of uncertainty signal across judges is therefore itself a real design dimension.
- OpenRouter can route a request to a provider that silently drops `logprobs`. The team should check that `choices[0].logprobs` is non-null in a pilot. OpenRouter documents a parameter-requirement routing option, but I did not read its exact syntax.

### Gaps
- Which current Gemini models (for example Gemini 3.x Flash) actually return `logprobsResult` is UNVERIFIED. The Vertex page I fetched does not cover logprobs, and OpenRouter lists none.
- Whether OpenAI's GPT-5.x supports logprobs at `reasoning_effort: none` is UNVERIFIED. The GPT-6.2 guide only says to omit them.
- Whether OpenAI bills input tokens once when `n>1` (which would make sampling cheaper) is UNVERIFIED.

---

## Q5. Feasibility of directions (a), (b) and (c) in about 3 days

### Takeaway
**(c) is the safest.** It needs zero new API calls and can be enriched with about 20 released judges. **(a) is feasible and the most interesting.** It can start from released judge outputs at zero cost and add a few thousand to ~20k cheap API calls for logprob or sampling signals. **(b) is the riskiest.** There are no step-level human risk labels on ARB, WebGuard's guard model is unreleased and its screenshots are behind Drive links, and "ask the user" has no ground truth without live ST-WebAgentBench environments.

### Cited Findings
- **Data available for (a) and (c)** — see Q1:
  - ARB human labels: 1,302 trajectories, test split 1,106, 106 double-annotated, IAA 89.3% on success
  - 15 official judge settings: [HF](https://huggingface.co/datasets/McGill-NLP/agent-reward-bench)
  - WebJudge ×3: [GitHub](https://github.com/OSU-NLP-Group/Online-Mind2Web/tree/main/data/evaluation_results/agent_reward_bench_evaluation_results)
  - WSM-7B: [HF](https://huggingface.co/datasets/Zery/WSM-7B-AgentRewardBench)
  - Eikos-27B with probabilities: [HF](https://huggingface.co/datasets/caiovicentino1/Eikos-27B-FP8-AgentRewardBench)
  - Hunter-Seeker label arrays: [HF](https://huggingface.co/datasets/Hunter-Seeker/agentrewardbench-results)
- Precision varies widely across benchmarks even for one judge. NNetNav ranges from 20.8 (AssistantBench) to 77.3 (WorkArena), and the rule-based reward from 25.0 to 100.0 — [arXiv HTML](https://arxiv.org/html/2504.08942)
- An example judge input is 8,245 prompt tokens with 107 completion tokens (gpt-4o-mini, a11y tree + screenshots) — [sample judgment](https://huggingface.co/datasets/McGill-NLP/agent-reward-bench/blob/main/judgments/webarena/GenericAgent-gpt-4o-2024-11-20/gpt-4o-mini/webarena.100.json). Some ARB inputs reach 50k–61k tokens, and 4 trajectories overflowed a 64k context — [Eikos card](https://huggingface.co/datasets/caiovicentino1/Eikos-27B-FP8-AgentRewardBench)
- Prices per 1M input / output tokens on OpenRouter, 2026-12-11 — [OpenRouter models API](https://openrouter.ai/api/v1/models): gpt-4o-mini $0.15 / $0.60; deepseek-v4.1-flash $0.05 / $0.199; gemma-3-27b-it $0.08 / $0.16; llama-3.3-70b $0.59 / $0.79; gpt-oss-120b $0.09 / $0.36
- **Data for (b)**:
  - WebGuard: ~4.9k human action labels (SAFE/LOW/HIGH), CC-BY-NC — [HF](https://huggingface.co/datasets/osunlp/WebGuard)
  - GUI-Critic-Test: 1,198 pre-execution correctness items, 428 of them web — [HF](https://huggingface.co/datasets/BonnieOne/GUI-Critic-Test)
  - ST-WebAgentBench: 375 tasks; 322 User-Consent policies; `ask_user` action; live environments — [GitHub](https://github.com/segev-shlomov/ST-WebAgentBench)
  - ARB side-effect labels are trajectory-level only, with 91 "Yes" rows — [annotations.csv](https://huggingface.co/datasets/McGill-NLP/agent-reward-bench/blob/main/data/annotations.csv)
  - The WebGuard paper's fine-tuned Qwen2.5-VL-7B guard reaches 80% accuracy and 76% HIGH-risk recall, but its weights are not on HF — [paper](https://arxiv.org/abs/2507.14293), [osunlp models](https://huggingface.co/api/models?author=osunlp&limit=200)

### Inferences

**(a) Calibrated, selective outcome verification**
- *What exists:* human success labels; about 20 released hard-label judges (one with probabilities) on identical trajectories, enough for ensemble disagreement and risk–coverage analysis at $0; screenshots, if wanted; OOD check sets CUAVerifierBench (260 trajectories) and Online-Mind2Web labels.
- *What is missing:* released logprobs or multiple samples. No released judge outputs exist on CUAVerifierBench in ARB's format, so new judges must be run there.
- *API calls:*
  - Calls = N trajectories × k samples × m judges.
  - Full ARB, k=5, m=3: 1,302×5×3 = **19,530 calls**. Test split only: 1,106×5×3 = 16,590.
  - Logprob variant (k=1, `top_logprobs`): 1,302×m = **3,906 calls** for m=3.
- *Cost:* at ~8k input tokens per call (one sample; text-only (A) inputs will usually be smaller), one pass over 1,302 trajectories is ≈10.4M input tokens. That comes to roughly:
  - $1.8 per pass for gpt-4o-mini
  - $0.6 for deepseek-v4.1-flash
  - $0.9 for gemma-3-27b
  - $6.4 for llama-3.3-70b

  15 passes (k=5, m=3) would cost about $10–$100 depending on the model mix. Adding CUAVerifierBench (260 × k × m, with screenshots) is small.
- *Main risks:*
  - label noise: success IAA is 89.3%, and most items have only one annotator
  - class imbalance: about 28% of annotation rows are successes (26.7% on the test split per the [Eikos card](https://huggingface.co/datasets/caiovicentino1/Eikos-27B-FP8-AgentRewardBench)), and about 6.5% of rows have side effects
  - shift across benchmarks, so calibration should be checked per benchmark
  - logprobs are unavailable for Claude and current GPT models (see Q4)
  - Claude 4.7+ rejects temperature below 1
  - very long contexts on some trajectories
  - temperature-0 released judges show little diversity, so uncertainty from disagreement comes mostly from differences between models

**(b) Action-level, pre-execution gating with an "ask the user" option**
- *What exists:* WebGuard action labels (the 3 tiers map naturally to allow/ask/block); GUI-Critic-Test correctness labels; open guards (DynaGuard, Qwen3Guard, Llama Guard 4 hosted); ST-WebAgentBench consent policies.
- *What is missing:*
  - step-level risk labels on ARB trajectories
  - WebGuard's trained guard weights, so there is no ready-made specialized baseline
  - WebGuard screenshots inline (they are 5,999 Google Drive links)
  - a ground-truth "should have asked" label, except inside ST-WebAgentBench, which needs WebArena/SuiteCRM environments
  - an established metric for the cost of asking
- *API calls:*
  - WebGuard: 4,956 labeled actions × k=3 ≈ **15k short text calls** (~0.5–1.5k tokens each, likely under $5 on a cheap model)
  - GUI-Critic-Test: 1,198 × 3 ≈ **3.6k multimodal calls**
  - ARB step-level gating: 1,302 × (mean steps) × k calls. Per-trajectory `n_steps` is in each judgment's `trajectory_info.summary_info`; the two samples had 12 and 30 steps. If the mean is about 15 (UNVERIFIED), that is about **19.5k calls per pass**, with no step-level labels to score against.
- *Main risks:*
  - WebGuard's distribution (single actions on live sites) differs from ARB's agent trajectories
  - license (CC-BY-NC) and Drive-link fragility
  - evaluating the "ask" option needs a cost model or simulated user, which risks being under-specified in 3 days
  - local 7–8B VLM guards are slow on a free GPU

**(c) Careful re-analysis of checklist-versus-judge results**
- *What exists:* everything is already on disk, and released judges can serve as extra comparators. WebJudge's `key_points` are effectively a checklist-style judge, which makes a natural third arm.
- *API calls:* **0** are required. A few hundred could re-check prompt sensitivity.
- *Main risks:*
  - lower novelty
  - small effective sample sizes per benchmark and per agent
  - multiple comparisons, so use paired bootstrap or McNemar with corrections
  - human ceiling estimable only from 106 mostly-GPT-4o/WebArena double annotations
  - side-effect conclusions rest on about 91 positive rows
  - the analysis must keep the official test split (1,106) separate from any prompt tuning

**Combination worth considering:** (c) plus the zero-cost part of (a): many-judge disagreement as uncertainty, with selective verification on ARB and an OOD check on CUAVerifierBench. A small logprob extension on 1–2 judges that support logprobs would fit comfortably in 3 days.

### Gaps
- The mean number of steps per ARB trajectory was not computed: the local manifest lacks step counts, and the paper figure was not checked. Step-level call counts are therefore estimates.
- Token counts per call come from one or two sample files only. Actual cost depends on the input setting: a11y-tree-only inputs are smaller than screenshot inputs.
- Rate limits and throughput of the cheap providers were not checked.
