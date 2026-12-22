# Build and acceptance checklist

Run all commands on Ubuntu 22.04 with ROS 2 Humble.

## Clean build

```bash
source /opt/ros/humble/setup.bash
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/local_setup.bash
```

## Static model checks

```bash
xacro src/mobile_manipulator_lab/urdf/mobile_manipulator.urdf.xacro > /tmp/mobile_manipulator.urdf
check_urdf /tmp/mobile_manipulator.urdf
```

The root must be `base_footprint`. The arm must be connected by
`arm_mount_joint`, which is fixed. The six commandable joints are
`arm_joint_1` through `arm_joint_6`.

## Runtime acceptance

1. Start the complete experiment with `./run-full-lab.sh`.
2. For diagnostics only, start `./run-lab.sh` and `./sitl-start.sh` in separate terminals.
3. Check controllers:

   ```bash
   ros2 control list_controllers
   ```

   Both `joint_state_broadcaster` and `manipulator_controller` must be active.

4. Check state and TF:

   ```bash
   ros2 topic hz /joint_states
   ros2 run tf2_ros tf2_echo base_link arm_tool_link
   ```

5. Move the arm:

   ```bash
   ros2 run mobile_manipulator_lab send_demo_trajectory.py
   ```

6. In MAVProxy use `mode manual`, `arm throttle`, then cautious RC overrides.
7. Verify that the base and arm move at the same time without collisions or
   controller conflicts.
