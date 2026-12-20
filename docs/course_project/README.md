# Course project materials

[Report](report.pdf) · [LaTeX source](report.tex) · [Slides](slides.pptx) · [Results](results.json)

Run the following command from the repository root with Python 3.10 or later.

```bash
python3 -B docs/course_project/verify_results.py
```

The script checks the file hashes, legality and post-extraction connectivity of the 26 retained [report snapshots](evidence/). It uses the 79 recorded metric entries to reconstruct the baseline and selected results and check the candidate decisions. Some measurements appear in more than one run. Only the entries with a `snapshot` field include the original evaluator files.

The measurements come from the team’s original experiment. The commit and source hashes in `results.json` identify that experiment. The study stopped during `bp_be` after six candidates. Its last search checkpoint still says `running`, while the study records `waiting_resource`.

To compile the four-page report, run `pdflatex report.tex` twice in this directory with the ACM class, TikZ and PGFPlots installed.
