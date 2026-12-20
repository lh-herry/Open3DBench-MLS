# MLS v3 · Timing-guided metal layer sharing for 3D global routing

**Tongbin Zhao (赵同彬) and Han Liu (刘函)**

Peking University · VLSI CAD · Fall 2026

[Report (PDF)](docs/course_project/report.pdf) · [Slides (PowerPoint)](docs/course_project/slides.pptx) · [Source code](opt-code/mls_v3/) · [Measurements](docs/course_project/results.json)

## 1. Overview

In a face-to-face stack, a branch of a logic net can use spare tracks on the memory die by crossing two hybrid bonding terminals (HBTs). The detour may relieve congestion, but the extra vias and HBTs can increase delay. We use timing measured after detailed routing to decide which branches to move.

The input is a placed post-CTS design with technology and timing libraries, clock constraints and preassigned HBTs. The output is a routed OpenDB database (`5_1_grt.odb`) with per-die guides and updated connectivity. We keep cells, I/O pins and existing HBTs fixed. Collapsing the new HBT pairs must recover the original netlist.

## 2. Method and contributions

1. **Timing feedback.** We replay static timing analysis on the final ODB, SPEF and SDC in the evaluator’s Liberty order. On `bp_fe`, the replay covers all 3,593 violated endpoints. The earlier capped global-routing analysis covered 18.7% of its violated endpoints.
2. **Branch selection.** We scan until 32 nets have legal proposals. Geometric spanning-tree cuts and extracted RC subtrees identify branches of at most 32 sinks, including branches of high-fanout nets. An RC delay estimate and congestion cost rank candidate HBT pairs.
3. **Search and evaluation.** Each batch contains six proposals. The full search retains up to three states. Every candidate that passes global routing goes through the official detailed routing, parasitic extraction and timing flow. We require a total negative slack (TNS) gain beyond measured variation, no regression in worst negative slack (WNS), DRC count or wirelength, and no HBT excess.

The project implements the search and feedback loop in Python and Tcl. We added a read-only FastRoute resource export and Tcl hooks to collect routing data. Open3DBench supplies the reference router and benchmark interface. The official evaluator uses TritonRoute, OpenRCX and OpenSTA without changes.

## 3. Results

On `bp_fe`, moving five of the 703 sinks on `net1194` through two new HBTs reduced the magnitude of TNS by **3.88%** and WNS by **16.78%**. The final route had 81 fewer DRC violations and used 4,889.53 µm less wire.

| Run on `bp_fe` | New candidates | TNS (ns) | WNS (ns) | DRC count | Wirelength (µm) | HBTs |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 0 | −8,828.74 | −4.00944 | 4,257 | 1,378,685.12 | 1,149 |
| Coverage control | 12 | −8,526.27 | −3.78425 | 4,066 | 1,375,621.14 | 1,151 |
| Full cold start | 12 | −8,486.05 | −3.33646 | 4,176 | 1,373,795.59 | 1,151 |
| Full warm start | 40 | −8,486.05 | −3.33646 | 4,176 | 1,373,795.59 | 1,151 |

The coverage control uses global-routing timing and a single search state. The cold start uses detailed-routing feedback and no prior solutions. It took 75.9 minutes, including official evaluations. The warm start retained the cold winner. The table reports the worst value of each metric over repeated evaluations.

**Scope.** Only `bp_fe` completed all three runs. The `bp_be` transfer run stopped for lack of disk space after six of twelve candidates. None passed all acceptance checks. The other six designs have no MLS v3 results.

## 4. Repository structure

| Directory | Contents |
|---|---|
| [OpenROAD-GRT](OpenROAD-GRT/) | Reference global-routing source and per-die flow |
| [opt-code/baseline](opt-code/baseline/) | Instrumented router shared by the control and MLS runs |
| [opt-code/mls_v3](opt-code/mls_v3/) | Timing replay, proposals, search and experiment driver |
| [opt-code/mls_v1](opt-code/mls_v1/) and [mls_v2](opt-code/mls_v2/) | Reused geometry, OpenDB transactions, SPEF parsing and evaluation routines |
| [opt-code/scripts](opt-code/scripts/) | Build and baseline commands |
| [docs/course_project](docs/course_project/) | Report, slides, measurements and evaluator records |

## 5. Getting started

Use Python 3.10 or later. The [offline checks](docs/course_project/) need only the Python standard library.

```bash
git clone --branch main https://github.com/lh-herry/Open3DBench-MLS.git
cd Open3DBench-MLS
python3 -B docs/course_project/verify_results.py
```

For routing, use a Linux host with Bash, Git and Docker. Download the [Open3DBench public inputs](https://drive.google.com/file/d/1BvkJXGITgEXt2EHV_bVx3Fz9HOedyWXk/view?usp=sharing) and put the enclosed archive under `input/`. The experiments used `nangate45_3D` and the image ID below. Obtain the matching image from the contest release. The tag alone does not establish that the image matches.

```bash
archive=input/open3dbench_8cases_post_hbt_input_20260724.tar.gz
echo "d27c12edb98bbda2c250f879b46361bce5d1d574f69b9bb2aec68c6049f6af2b  $archive" | sha256sum -c -
tar -xzf "$archive" -C input
docker pull gaocr/3dbench-contest:20260914
export OPEN3DBENCH_CONTEST_IMAGE=sha256:8a864301a76c7af524872704eec3e2b418d07149d59ce7400f9b56475676a28f
docker image inspect "$OPEN3DBENCH_CONTEST_IMAGE" --format '{{.Id}}'
```

## 6. Reproducing the experiment

Run these commands from the repository root on the host. Build the instrumented router first. The two baseline commands give a separate single-run check of the routing and evaluation setup.

```bash
./opt-code/scripts/build.sh 32
./opt-code/scripts/run_baseline.sh baseline
./opt-code/scripts/evaluate.sh baseline
```

The study measures its own baseline twice and runs the coverage control and cold start on `bp_fe`. It uses eight threads for global routing and up to two concurrent 32-thread evaluations. Keep more than 30 GiB free throughout the run.

```bash
python3 -B opt-code/mls_v3/study.py prepare
python3 -B opt-code/mls_v3/study.py resume
python3 -B opt-code/mls_v3/study.py report
```

See [experiment options](opt-code/mls_v3/) for checkpoints, transfer runs and the original warm-start dependencies. The input bundle, evaluator image and historical routing databases are external to this repository.

## 7. Acknowledgements

This course project builds on [Open3DBench, EDA contest release](https://github.com/lamda-bbo/Open3DBench/tree/EDA_contest), [OpenROAD](https://github.com/The-OpenROAD-Project/OpenROAD) and the [team development branch](https://github.com/FreeBUN-maker/Open3DBench/tree/contest). The [report](docs/course_project/report.pdf) discusses prior work on metal layer sharing and 3D routing.
