#!/usr/bin/env python3
"""Cross-check the published tables and the retained official reports, offline."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "opt-code/mls_v2"))
from artifacts import identity
from official import assess_official, conservative, validate_result


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    data = json.loads((HERE / "results.json").read_text(encoding="utf8"))
    reports = data["official_reports"]
    require(len(reports) == data["verified_unique_official_reports"], "Report count changed")
    snapshots = set()
    for key, run in reports.items():
        if "snapshot" not in run:
            continue
        folder = HERE / "evidence" / Path(key).name
        require(folder == HERE / run["snapshot"], key)
        env = data["environments"][run["environment_id"]]
        require(identity(env) == run["environment_id"], key)
        metrics = validate_result(dict(run, report=str(folder), environment=env), env, run["artifacts"])
        require(metrics["hbt_excess_count"] == 0, key)
        snapshots.add(key)

    baseline = {}
    print("Case   Run         TNS (ns)   WNS (ns)    DRC   Wirelength (um)   HBT")
    for row in data["rows"]:
        case, arm = row["case"], row["arm"]
        ids = row["reports"]
        require(len(set(ids)) == len(ids) == row["repeats"] and snapshots.issuperset(ids), arm)
        samples = [reports[k]["metrics"] for k in ids]
        require(all(m["case"] == case and m["hbt_count"] == row["hbt_count"] for m in samples), arm)
        require(all(row[k] == v for k, v in conservative(samples).items()), arm)
        if arm == "baseline":
            baseline[case] = samples
        else:
            require(assess_official(baseline[case], samples)["accepted"], arm)
        print(f"{case:6} {arm:10} {row['tns_ns']:9.2f} {row['wns_ns']:10.5f} "
              f"{row['drc']:6} {row['drt_wirelength_um']:16.2f} {row['hbt_count']:5}")

    for stage in data["stages"]:
        if not stage.get("candidates"):
            continue
        name = stage["case"] + "/" + stage["arm"]
        accepted = improved = evaluated = 0
        for trial in stage["candidates"]:
            if not trial.get("reports"):
                continue
            samples = [reports[key]["metrics"] for key in trial["reports"]]
            check = assess_official(baseline[stage["case"]], samples, trial["assessment"]["tns_noise_ns"])
            require(check == trial["assessment"], name + "/" + trial["id"])
            evaluated += 1
            accepted += int(check["accepted"])
            improved += int(check["measured"]["tns_ns"] > 0)
        require(evaluated == stage["evaluated_candidates"], name)
        print(f"{name}   {evaluated}/{stage['budget']} evaluated, {improved} improved TNS, {accepted} accepted")
    print(f"Checked {len(snapshots)} complete report snapshots and {len(reports)} metric records.")


if __name__ == "__main__":
    main()
