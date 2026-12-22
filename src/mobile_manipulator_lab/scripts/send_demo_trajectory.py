#!/usr/bin/env python3
"""Send a safe demonstration trajectory to the six-axis arm."""

import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from builtin_interfaces.msg import Duration
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint


JOINTS = [f"arm_joint_{index}" for index in range(1, 7)]


class DemoTrajectory(Node):
    def __init__(self):
        super().__init__("send_demo_trajectory")
        self.client = ActionClient(
            self,
            FollowJointTrajectory,
            "/manipulator_controller/follow_joint_trajectory",
        )

    def run(self):
        self.get_logger().info("Waiting for manipulator controller...")
        if not self.client.wait_for_server(timeout_sec=15.0):
            raise RuntimeError("Manipulator trajectory action is unavailable")

        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = JOINTS
        for seconds, positions in (
            (3, [0.0, -0.55, 0.65, 0.0, 0.35, 0.0]),
            (6, [0.45, -0.35, 0.45, 0.35, -0.25, 0.35]),
            (9, [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]),
        ):
            point = JointTrajectoryPoint()
            point.positions = positions
            point.time_from_start = Duration(sec=seconds)
            goal.trajectory.points.append(point)

        future = self.client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, future)
        handle = future.result()
        if handle is None or not handle.accepted:
            raise RuntimeError("Trajectory goal was rejected")
        self.get_logger().info("Trajectory accepted")
        result = handle.get_result_async()
        rclpy.spin_until_future_complete(self, result)
        self.get_logger().info("Demonstration trajectory finished")


def main(args=None):
    rclpy.init(args=args)
    node = DemoTrajectory()
    try:
        node.run()
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
