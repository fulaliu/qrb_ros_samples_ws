# qrb_ros_samples_ws

MoveIt Pro and MuJoCo adaptations of selected robotics examples from Qualcomm's [qrb_ros_samples](https://github.com/qualcomm-qrb-ros/qrb_ros_samples), plus a QRB Follow-Me reference application. This workspace combines reusable ROS 2 interfaces, MoveIt Pro Behavior plugins, robot configurations, and simulation resources.

The goal is to preserve each sample's workflow while replacing Gazebo-specific simulation and UI integration with MoveIt Pro equivalents. **Not every sample is an unchanged upstream port:** the Follow-Me pipeline adds integration code and Qualcomm inference dependencies.

See the [migration guide](docs/migration_guide.md) for architecture, a migration checklist, validation, and platform-specific considerations.

## Samples and packages

| Example | Main package(s) | Scope |
| --- | --- | --- |
| Pick and place | [`rml63_sim`](src/rml63_sim), [`qrb_pick_place_core`](src/qrb_pick_place_core) | RML-63 pick-and-place sequence using MoveIt Pro planning and an Objective. |
| Simple AMR motion | [`qrb_amr_sim`](src/qrb_amr_sim) | Differential-drive base in MuJoCo, controlled from MoveIt Pro. |
| AMR navigation and SLAM | [`qrb_amr_nav_sim`](src/qrb_amr_nav_sim) | Cartographer mapping and Nav2 navigation in the Ionic world. |
| Remote assistant | [`qrb_remote_assistant_sim`](src/qrb_remote_assistant_sim), [`simulation_remote_assistant`](src/simulation_remote_assistant) | Remote-assistant workflow with adapted simulation and navigation infrastructure. Detection backend availability depends on the target environment. |
| **Follow-Me** | [`qrb_followme`](src/qrb_followme), [`qrb_behaviors`](src/qrb_behaviors), [`qrb_followme_behaviors`](src/qrb_followme_behaviors) | RGB-D person detection, Re-ID target selection, and target-following velocity control; includes a simulated moving person. |

Supporting packages include [`qrb_ros_people_reid`](src/qrb_ros_people_reid), [`qrb_ros_people_reid_msgs`](src/qrb_ros_people_reid_msgs), and [`qrb_ros_slam_msgs`](src/qrb_ros_slam_msgs). See each package's README for its exact API and runtime dependencies.

## Requirements

- ROS 2 Jazzy and a compatible MoveIt Pro installation, CLI, and valid license. Confirm the MoveIt Pro version against your project's configured base image.
- Docker and a working MoveIt Pro user workspace build environment.
- For Qualcomm QNN inference: a compatible **ARM64 Qualcomm device**, QNN runtime, required ROS packages, and model binaries. These are not provided by a generic x86_64 simulator image.

**Cross-platform boundary:** Behavior plugins and shared ROS interfaces should build and load on x86_64 without Qualcomm NPU hardware. Hardware-dependent YOLO/Re-ID inference belongs to the Qualcomm ROS runtime and must fail clearly when unavailable. Simulation does not by itself validate NPU inference.

## Build and run

From the repository root:

```bash
moveit_pro configure -w "$PWD" -c qrb_followme
moveit_pro build user_workspace
moveit_pro run
```

Replace `qrb_followme` with `rml63_sim`, `qrb_amr_sim`, `qrb_amr_nav_sim`, or `qrb_remote_assistant_sim` to select another robot configuration. When a configuration needs additional system or ROS dependencies, build the user image first:

```bash
moveit_pro build user_image
moveit_pro build user_workspace
```

To run the Follow-Me package's tests:

```bash
moveit_pro test -c qrb_followme
```

For Follow-Me model preparation, launch files, topic expectations, and the distinction between simulation and hardware execution, read [`src/qrb_followme/README.md`](src/qrb_followme/README.md).

## Documentation

- [Migration guide](docs/migration_guide.md): how to adapt a ROS 2/Gazebo sample to MoveIt Pro, with Follow-Me-specific architecture notes.
- [Follow-Me application](src/qrb_followme/README.md): deployment and Objective configuration.
- [Follow-Me Behavior](src/qrb_followme_behaviors/README.md): depth-based target control and Behavior inputs.
- [People Re-ID](src/qrb_ros_people_reid/README.md): feature extraction and similarity services.

## Provenance and licenses

Packages copied from upstream should retain their license notices and accurate `VENDORED.md` metadata. Locally developed packages, including the People Re-ID integration, should not claim a nonexistent upstream repository. See the relevant package licenses and scene asset license manifests. Do not assume all packages share one license.

## Optional migration automation

If present in your checkout, [`.claude/skills/migrate-to-moveit-pro`](.claude/skills/migrate-to-moveit-pro/SKILL.md) provides optional Claude Code migration guidance. The Markdown guide above is usable independently of that tool.
