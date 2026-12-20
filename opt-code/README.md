# Routing code

The [setup instructions](../README.md#5-getting-started) specify the official inputs and Docker image. Run the commands from the repository root on a Linux host.

The reference launcher `start_contest_docker.sh` mounts [OpenROAD-GRT](../OpenROAD-GRT/). The scripts under [scripts](scripts/) mount [baseline](baseline/) at the same location inside the container. Build this second overlay for MLS. It includes the resource export and the hooks used by the planner. Rebuild after switching overlays.

The [MLS v3 driver](mls_v3/) imports helper code from both earlier versions. The v1 planner supplies geometry and the Tcl transaction layer. The v2 code supplies configuration, feedback parsing, candidate replay and the official acceptance checks.

## Tests

Run each suite in a separate Python process because the planners share module names. The tests use fixtures and simulated evaluator calls. They do not launch a routing job.

```bash
for dir in opt-code/mls_v{1,2,3} opt-code/baseline/flow_scripts/scripts_3D OpenROAD-GRT/flow_scripts/scripts_3D
do
    python3 -B -m unittest discover -s "$dir/tests" || exit 1
done
```
