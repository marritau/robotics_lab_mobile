"""Bring up Gazebo, the composite robot, ROS 2 control and RViz2."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    package_share = get_package_share_directory("mobile_manipulator_lab")
    ros_gz_share = get_package_share_directory("ros_gz_sim")
    model_path = os.path.join(package_share, "urdf", "mobile_manipulator.urdf.xacro")
    controllers_path = os.path.join(package_share, "config", "controllers.yaml")
    world_path = os.path.join(package_share, "worlds", "lab_world.sdf")
    rviz_path = os.path.join(package_share, "rviz", "mobile_manipulator.rviz")

    use_rviz = LaunchConfiguration("use_rviz")
    gz_args = LaunchConfiguration("gz_args")
    robot_description = ParameterValue(
        Command(["xacro ", model_path, " controllers_file:=", controllers_path]),
        value_type=str,
    )

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ros_gz_share, "launch", "gz_sim.launch.py")
        ),
        launch_arguments={"gz_args": gz_args}.items(),
    )

    state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="screen",
        parameters=[{"robot_description": robot_description, "use_sim_time": True}],
    )

    spawn = Node(
        package="ros_gz_sim",
        executable="create",
        output="screen",
        arguments=[
            "-name", "mobile_manipulator",
            "-topic", "robot_description",
            "-x", "0.0", "-y", "0.0", "-z", "0.01",
        ],
    )

    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        output="screen",
        arguments=[
            "/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock",
            "/platform_joint_states@sensor_msgs/msg/JointState[gz.msgs.Model",
        ],
        remappings=[("/platform_joint_states", "/joint_states")],
    )

    joint_state_broadcaster = Node(
        package="controller_manager",
        executable="spawner",
        output="screen",
        arguments=["joint_state_broadcaster", "--controller-manager", "/controller_manager"],
    )
    manipulator_controller = Node(
        package="controller_manager",
        executable="spawner",
        output="screen",
        arguments=["manipulator_controller", "--controller-manager", "/controller_manager"],
    )

    rviz = Node(
        package="rviz2",
        executable="rviz2",
        condition=IfCondition(use_rviz),
        output="screen",
        arguments=["-d", rviz_path],
        parameters=[{"use_sim_time": True}],
    )

    return LaunchDescription([
        DeclareLaunchArgument("use_rviz", default_value="true"),
        DeclareLaunchArgument("gz_args", default_value=f"-r -v 3 {world_path}"),
        gazebo,
        bridge,
        state_publisher,
        spawn,
        TimerAction(period=5.0, actions=[joint_state_broadcaster]),
        TimerAction(period=7.0, actions=[manipulator_controller]),
        TimerAction(period=3.0, actions=[rviz]),
    ])
