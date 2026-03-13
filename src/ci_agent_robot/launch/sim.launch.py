#!/usr/bin/env python3
import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution, Command, TextSubstitution

from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

from launch.actions import TimerAction


def generate_launch_description():

    pkg_share = get_package_share_directory('ci_agent_robot')

    urdf_path = os.path.join(pkg_share, 'urdf', 'robot.urdf.xacro')
    gz_bridge_params_path = os.path.join(pkg_share, "config", "gz_bridge.yaml")
    world_path = os.path.join(pkg_share, 'worlds', 'test_world.sdf')
    sim_time_arg = DeclareLaunchArgument("use_sim_time", default_value="True")

    existing_gz_path = os.environ.get("GZ_SIM_RESOURCE_PATH", "")


    set_gz_sim_resource_path = SetEnvironmentVariable(
        name="GZ_SIM_RESOURCE_PATH",
        value=TextSubstitution(
            text=(
                existing_gz_path
                + (os.pathsep if existing_gz_path else "")
                + pkg_share
                + os.pathsep
            )
        ),
    )

    gazebo_launch = IncludeLaunchDescription(
                    PythonLaunchDescriptionSource([os.path.join(
                        get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py'
                    )]), launch_arguments={'gz_args': [' -s -r -v4 ', world_path], 'on_exit_shutdown': 'true'}.items() #dont't forget the trailing space after -v4
        )
    
    # Publish robot description

    rsp_node = TimerAction(
        period=3.0,
        actions=[
            Node(
                package='robot_state_publisher',
                executable='robot_state_publisher',
                parameters=[{
                    'robot_description': Command(['xacro ', urdf_path])
                }],
                output='screen'
            )
        ]
    )

    # Spawn robot into Gazebo
    spawn_node = TimerAction(
        period=8.0,
        actions=[
            Node(
                package='ros_gz_sim',
                executable='create',
                arguments=[
                    '-file', '/ros2_ws/install/ci_agent_robot/share/ci_agent_robot/urdf/robot.urdf.xacro',
                    '-name', 'ci_agent_robot'
                ],
                output='screen'
            )
        ]
    )
    # Bridge Gazebo topics to ROS 2
    bridge_node = TimerAction(
        period=4.0,
        actions=[
            Node(
                package="ros_gz_bridge",
                executable="parameter_bridge",
                output="screen",
                arguments=[
                    "--ros-args",
                    "-p",
                    f"config_file:={gz_bridge_params_path}",
                ],
                parameters=[{"use_sim_time": LaunchConfiguration("use_sim_time")}],
            )
        ]
    )

    # Patrol node to drive the robot

    patrol_node = Node(
            package='ci_agent_robot',
            executable='patrol_node',
            output='screen'
        )

    # Telemetry recorder
    telem_node = Node(
            package='ci_agent_robot',
            executable='telemetry_recorder',
            output='screen'
        )

    ld = LaunchDescription()

    ld.add_action(sim_time_arg)
    ld.add_action(set_gz_sim_resource_path)
    ld.add_action(gazebo_launch)
    ld.add_action(rsp_node)
    ld.add_action(spawn_node)
    ld.add_action(bridge_node)
    ld.add_action(telem_node)
    ld.add_action(patrol_node)

    return ld

