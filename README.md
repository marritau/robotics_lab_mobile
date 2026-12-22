# Mobile manipulator: ArduPilot SITL + ROS 2

Laboratory project for a composite mobile robot. The mobile platform is driven
by ArduPilot Rover SITL through MAVProxy, while a six-axis Puma-class arm is
controlled independently by ROS 2 Humble and `joint_trajectory_controller`.

## Architecture

```text
MAVProxy -> ArduPilot Rover SITL -> UDP 9002/9003 -> ArduPilotPlugin -> wheels

ROS 2 FollowJointTrajectory -> manipulator_controller -> gz_ros2_control -> arm
                                      |
                                      +-> /joint_states -> TF -> RViz2
```

The wheel joints are deliberately absent from `ros2_control`. The arm joints
are deliberately absent from `ArduPilotPlugin`, so the two control loops cannot
claim the same actuator.

## Target environment

- Ubuntu 22.04 LTS (native installation recommended)
- ROS 2 Humble Desktop
- Gazebo Fortress (Ignition Gazebo 6, supplied by ROS 2 Humble)
- `ros_gz`, `gz_ros2_control`, ArduPilot SITL and MAVProxy
- 4 CPU cores and 8 GB RAM minimum; 16 GB RAM recommended

Kaggle is not supported because this project needs interactive Gazebo and RViz
windows, ROS discovery, local UDP traffic, and several persistent processes.
A discrete GPU is optional.

## Repository layout

```text
src/mobile_manipulator_lab/
  config/controllers.yaml              arm controller configuration
  launch/mobile_manipulator.launch.py  coordinated Gazebo/ROS/RViz launch
  rviz/mobile_manipulator.rviz         RViz display
  scripts/send_demo_trajectory.py      safe arm motion demonstration
  urdf/mobile_manipulator.urdf.xacro   composite robot and both control loops
  worlds/lab_world.sdf                 deterministic test world
run-lab.sh                              simulation launcher
run-sitl.sh                             ArduPilot SITL/MAVProxy launcher
sitl-start.sh                           assignment-compatible SITL entry point
run-full-lab.sh                         complete one-command demonstration
setup-dependencies.sh                   fetches pinned upstream dependencies
wildthumper.parm                        Rover parameters from the course
BUILD_AND_TEST.md                       acceptance checklist
```

## Install dependencies

The commands below are intended for Ubuntu 22.04.

Fetch the exact upstream revisions used for the verified experiment:

```bash
bash ./setup-dependencies.sh
```

```bash
sudo apt update
sudo apt install -y \
  ros-humble-desktop \
  ros-humble-ros-gz \
  ros-humble-gz-ros2-control \
  ros-humble-ros2-control \
  ros-humble-ros2-controllers \
  ros-humble-xacro \
  python3-colcon-common-extensions \
  python3-future \
  python3-rosdep \
  rapidjson-dev

sudo rosdep init 2>/dev/null || true
rosdep update
rosdep install --from-paths src --ignore-src -r -y
```

ArduPilot's setup script may request additional system packages:

```bash
./3rdparty/ardupilot/Tools/environment_install/install-prereqs-ubuntu.sh -y
. ~/.profile
```

## Build

Build the Gazebo plugin first:

```bash
cmake -S 3rdparty/ardupilot_gazebo -B 3rdparty/ardupilot_gazebo/build \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo
cmake --build 3rdparty/ardupilot_gazebo/build -j"$(nproc)"
```

Then build the ROS workspace:

```bash
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/local_setup.bash
```

No absolute machine-specific paths are stored in the ROS package.

The `ardupilot_gazebo` submodule is pinned to commit `16dcb68`, which targets
Ignition Gazebo 6 / Fortress. Newer upstream commits target Gazebo Harmonic and
do not build against the standard Ubuntu 22.04 + ROS 2 Humble environment.

## Run the complete experiment

The recommended submission/demo command starts Gazebo, ROS 2 control, RViz2,
ArduPilot SITL and MAVProxy together:

```bash
bash ./run-full-lab.sh
```

The 12-second delay is intentional: Gazebo must bind the JSON FDM socket before
SITL starts sending servo frames. Stop the complete experiment with `Ctrl+C`.

## Run components separately (diagnostics)

Terminal 1 - Gazebo, robot, controllers and RViz2:

```bash
bash ./run-lab.sh
```

Terminal 2 - ArduPilot SITL and MAVProxy:

```bash
bash ./sitl-start.sh
```

Terminal 3 - arm demonstration:

```bash
source /opt/ros/humble/setup.bash
source install/local_setup.bash
ros2 run mobile_manipulator_lab send_demo_trajectory.py
```

## MAVProxy demonstration

Wait for the EKF and controller connection, then enter commands gradually:

```text
mode manual
arm throttle
rc 3 1550
rc 1 1550
rc 3 1500
rc 1 1500
```

RC channel mapping follows `wildthumper.parm`. Use small deviations from 1500
during the first test and keep the Gazebo emergency stop accessible.

## ROS 2 demonstration

```bash
ros2 control list_controllers
ros2 topic echo /joint_states --once
ros2 run tf2_ros tf2_echo base_link arm_tool_link
ros2 action list
ros2 run mobile_manipulator_lab send_demo_trajectory.py
```

Expected active controllers:

- `joint_state_broadcaster`
- `manipulator_controller`

The action is `/manipulator_controller/follow_joint_trajectory`.

## Design and stability notes

- `arm_mount_joint` rigidly attaches the arm to the mounting plate.
- Every physical link has mass and a positive diagonal inertia tensor.
- Collision geometry uses primitive shapes to avoid expensive mesh contacts.
- The 42 kg base and low center of mass compensate for the arm payload.
- Joint damping suppresses startup oscillations.
- The supplied trajectory keeps the arm in a conservative envelope above the
  platform and returns it to the home pose.
- Gazebo and all ROS nodes use simulation time from `/clock`.

## Submission demonstration

1. Show a clean `colcon build`.
2. Launch the simulation and SITL.
3. Show the fixed arm mount and complete TF tree in RViz2.
4. Show `/joint_states` and both active controllers.
5. Drive the base from MAVProxy.
6. While the base moves, run the arm trajectory from ROS 2.
7. Show that neither controller reports conflicts and that the robot remains
   stable without self-collision.

Detailed checks are in [BUILD_AND_TEST.md](BUILD_AND_TEST.md).

The submission report for Уразметова Маргарита, group ИПИИ, is available as
[report/Лабораторная_работа_мобильный_манипулятор.pdf](report/Лабораторная_работа_мобильный_манипулятор.pdf). Its editable HTML source is
[report/REPORT.html](report/REPORT.html).

## Cleanup after submission

All project-generated data is contained in this repository directory. To free
space without deleting source code:

```bash
rm -rf build install log sitl 3rdparty/ardupilot_gazebo/build
```

After the work has been accepted and backed up, the entire cloned directory can
be deleted. Do not remove the original lecture PDFs unless they are no longer
needed.
