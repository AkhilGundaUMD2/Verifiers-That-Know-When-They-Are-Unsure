# Final report

`final_report.tex` is the report, *Verifiers That Know When They Are Unsure: Reviewing
Web-Agent Side Effects, and What Earlier Checks Add*, in the ICML 2027 style. It evaluates
post-hoc verifiers on AgentRewardBench's recorded runs, where the goal is the most accurate
verifier rather than the safest agent, and treats read-only permissions and a pre-action gate
as an exploratory extension. The main text (through
Section 9) is 8 pages; the Use of AI Tools statement, references and appendices follow and do
not count toward the limit.

## Build

With pdfLaTeX (TeX Live, TinyTeX or MiKTeX):

```bash
pdflatex final_report && bibtex final_report && pdflatex final_report && pdflatex final_report
```

On Overleaf, upload this folder without `build/` and keep the compiler at pdfLaTeX.

## Files

| File | What it is |
|---|---|
| `final_report.tex` | the report |
| `final_report.bib` | the bibliography, written by `make_bib.py` from `citations.txt` (arXiv IDs, titles and authors fetched from arXiv) and `manual.bib` (sources not on arXiv); rebuild it rather than editing it |
| `figures/` | TikZ/pgfplots figures with their data written in, so the folder compiles on its own. `overview.tex` is drawn by hand; the others are generated from `results/` by `python run_experiments.py --only paper_figures` |
| `icml2027.sty`, `icml2027.bst`, `fancyhdr.sty`, `algorithm.sty`, `algorithmic.sty` | the ICML 2027 template, unchanged |
| `rubric.md` | the course's requirements for the report and the code |

Every number in the text is traced to its results file in
[`results/phase1-numbers.md`](../../results/phase1-numbers.md) and
[`results/phase2-numbers.md`](../../results/phase2-numbers.md).
