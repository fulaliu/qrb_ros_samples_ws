# Migration guide: ROS 2 and Gazebo samples to MoveIt Pro

This guide shows how to move an existing ROS 2 robotics application onto MoveIt Pro without rewriting what it does. Port the application in stages, validating each stage before moving on: understand the application, rebuild its world in the MoveIt Pro Simulator, configure the robot and controllers, then port its behavior. Preserve the original design and document any necessary deviations.

## Migration stages

| Stage | Outcome |
| --- | --- |
| [Pre-reqs](#pre-reqs) | Required tools, source, and ground rules |
| [1. Triage the Application](#stage-1-triage-the-application) | Dependencies and hidden configuration identified |
| [2. Set Up the Workspace](#stage-2-set-up-the-workspace) | Workspace and robot configuration package build |
| [3. Rebuild the World in MuJoCo](#stage-3-rebuild-the-world-in-mujoco) | Robot and scene load and move offline |
| [4. Robot Configuration and Controllers](#stage-4-robot-configuration-and-controllers) | Robot moves in the Desktop App |
| [5. Port the Behavior](#stage-5-port-the-behavior) | Original workflow runs as Objectives or ROS nodes |
| [6. Hand It Over](#stage-6-hand-it-over) | Another developer can reproduce and validate the port |

## Pre-reqs

Use a compatible MoveIt Pro CLI, license, Docker environment, and ROS 2 Jazzy workspace. Follow the [MoveIt Pro documentation](https://docs.picknik.ai/) and use the matching release of [moveit_pro_example_ws](https://github.com/PickNikRobotics/moveit_pro_example_ws) as a reference. Obtain the original application's source, simulation assets, launch files, and dependency packages.

**Ground rules:** preserve the original workflow, avoid unnecessary changes to vendored code, generate converted assets with scripts, and document every intentional deviation.

## Stage 1: Triage the Application

Inspect `package.xml`, launch files, URDF/SRDF, controllers, sensor topics, service/action interfaces, and README instructions. Identify which parts depend on Gazebo, MoveIt 2, Nav2, SLAM, or hardware-specific inference. Record spawn poses and parameters supplied indirectly by launch files.

**Checkpoint:** a list of required components, their source files, and their MoveIt Pro counterparts.

## Stage 2: Set Up the Workspace

Create the workspace scaffolding (`Dockerfile`, `docker-compose.yaml`, `colcon-defaults.yaml`) and a robot configuration package under `src/`. Use a matching MoveIt Pro example package as the schema reference. Preserve upstream source and licenses for genuinely vendored packages.

```bash
moveit_pro configure -w <workspace> -c <package>
moveit_pro build user_workspace
```

Run `moveit_pro build user_image` first when additional system or ROS dependencies are needed.

**Checkpoint:** the workspace and robot configuration package build.

## Stage 3: Rebuild the World in MuJoCo

Convert the robot model and Gazebo world to MJCF, preserving robot poses, joint conventions, geometry, camera orientation, and sensor interfaces. Use conversion/post-processing scripts rather than hand-editing generated models. Check asset licenses and include paths.

- **Robot:** flatten meshes, convert URDF to MJCF, and post-process free joints, actuators, and collision geometry as needed.
- **Scene:** translate SDF primitives and Fuel models; use compatible meshes and PNG textures.
- **Sensors:** configure rangefinders and cameras, and measure their simulation performance impact.
- **Keyframes:** include every joint in the default reset pose, and match actuator count in `ctrl`.

**Follow-Me-specific note:** `qrb_followme/description/scene.xml` currently has 32 `qpos` values, including the person's seven-value free joint. Explicitly set the person pose in the `default` keyframe. A correct keyframe does not guarantee that the visible mesh touches the floor; check mesh origins and geom offsets as well. Keep `followme_camera` generation in `tools/add_base_camera.py`, not as a manual edit to generated XML.

**Checkpoint:** the scene loads in Python MuJoCo, resets consistently, and the robot moves as expected.

## Stage 4: Robot Configuration and Controllers

Set up `config/config.yaml`, robot descriptions, controller YAML, runtime launch, and Objectives. Confirm the controller command type and names, and validate teleoperation before adding application logic.

For a mobile base, verify that `diff_drive_controller` receives `geometry_msgs/msg/TwistStamped` where required. For an arm, verify its trajectory controller, planning groups, joint limits, and gripper behavior. Avoid assuming Gazebo's clock exists in the MoveIt Pro Simulator.

**Checkpoint:** the robot is visible in the Desktop App, controllers are active, and commands move it correctly.

## Stage 5: Port the Behavior

Use existing MoveIt Pro Behaviors and Objectives where possible. Convert hard-coded motion sequences into waypoints and Behavior Trees; retain original ROS nodes when that better preserves the application. For navigation, launch SLAM and Nav2 through the robot configuration and verify time and velocity-message compatibility.

### Follow-Me integration

The Follow-Me example separates:

- `qrb_behaviors`: reusable YOLO detection and Re-ID target selection Behaviors;
- `qrb_followme_behaviors`: application-specific target-following velocity control;
- `qrb_ros_people_reid`: locally developed ROS 2 feature-extraction/similarity runtime;
- `qrb_followme`: Objective, launch files, simulation person, and robot configuration.

The example Objective uses `match_threshold="0.7"` and `max_linear_speed="0.8"`. Treat these as application configuration values. RGB/depth alignment and camera intrinsics must agree with the detection coordinates.

**Platform boundary:** shared Behaviors and interfaces should build and load on x86_64 without Qualcomm NPU hardware. QNN-backed inference requires the compatible Qualcomm ARM64 runtime, models, and ROS services. Missing runtime services should return actionable failures rather than crashing the plugin process. An x86_64 simulation pass does not validate NPU inference.

**Checkpoint:** the original end-to-end workflow succeeds in its intended runtime environment.

## Stage 6: Hand It Over

Document run commands, dependencies, model preparation, configuration differences, known limitations, and verification results in the package README. Ask another developer to reproduce the workflow.

```bash
moveit_pro configure -w "$PWD" -c qrb_followme
moveit_pro build user_workspace
moveit_pro test -c qrb_followme
moveit_pro run
```

**Checkpoint:** another developer can build and run the port from its documentation.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `unknown instruction: else` during Docker build | A Dockerfile continuation `\` is missing or followed by whitespace. |
| MuJoCo model fails to load | Unsupported mesh/texture format, joint layout, or keyframe length. |
| Person floats after reset | Mesh origin, geom offset, and controller waypoint z. |
| Base ignores commands | `Twist` vs. `TwistStamped`, topic remapping, and active controller. |
| Depth and detections disagree | RGB/depth registration, intrinsics, letterboxing, and image dimensions. |
| Behavior loads but inference fails | Qualcomm runtime service, model, architecture, and topic availability. |
| Re-ID output appears stale | Clear output ports on unsuccessful matches. |
| Nav2 waits at time zero | Remove Gazebo-specific `use_sim_time:=true` where no `/clock` exists. |

## Appendix A: The Worked Examples

| Original sample | MoveIt Pro configuration | Validation |
| --- | --- | --- |
| `simulation_sample_pick_and_place` | `rml63_sim` | Run the QRB Pick and Place Objective. |
| `simulation_sample_amr_simple_motion` | `qrb_amr_sim` | Teleoperate the base. |
| `simulation_amr_navigation` and `simulation_2d_lidar_slam` | `qrb_amr_nav_sim` | Map and navigate to a clicked goal. |
| `simulation_remote_assistant` | `qrb_remote_assistant_sim` | Verify mapping, navigation, and the available detection backend. |
| Follow-Me integration | `qrb_followme` | Reset the simulated person and validate target selection and control with required runtime services. |

## Appendix B: Survey of qrb_ros_samples

Use the original [qrb_ros_samples](https://github.com/qualcomm-qrb-ros/qrb_ros_samples) source to determine whether each sample needs motion planning, mobile navigation, perception, or hardware-specific runtime integration. Do not mark a sample as fully ported until its end-to-end workflow has been validated.

## Appendix C: Asset Licenses

Keep upstream source and asset licenses intact. Refer to package-specific `VENDORED.md` records only for genuinely copied packages, and to scene asset manifests such as `src/qrb_remote_assistant_sim/description/assets/LICENSES.md` and `src/qrb_followme/description/assets/LICENSES.md`. The People Re-ID packages are local code and should not claim an upstream source that does not exist.
