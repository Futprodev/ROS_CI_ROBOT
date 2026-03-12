# CI Agent Robot (ROS2 Simulation Robot)

A ROS2-based mobile robot simulation designed for patrol and telemetry recording.
The project integrates Gazebo simulation, ROS2 nodes, and robot telemetry logging for analysis and future AI integration.

## Features

* ROS2 Jazzy compatible package
* Gazebo simulation environment
* Robot URDF/Xacro model
* Patrol node for robot movement
* Telemetry recorder node
* ROS–Gazebo bridge configuration
* Modular structure for AI navigation integration

## Project Structure

```
ci_agent_robot/
├── src/ci_agent_robot
│   ├── ci_agent_robot
│   │   └── telemetry_recorder.py
│   ├── launch
│   │   └── sim.launch.py
│   ├── config
│   │   └── gz_bridge.yaml
│   ├── urdf
│   │   └── robot.urdf.xacro
│   ├── worlds
│   │   └── test_world.sdf
│   ├── package.xml
│   ├── setup.py
│   └── setup.cfg
└── README.md
```

## Requirements

System:

* Ubuntu 24.04
* ROS2 Jazzy
* Gazebo Harmonic

ROS Dependencies:

* rclpy
* geometry_msgs
* nav_msgs
* ros_gz_bridge

Install dependencies:

```
sudo apt update
rosdep install --from-paths src --ignore-src -r -y
```

## Build

Clone repository:

```
git clone https://github.com/Futprodev/ROS_CI_ROBOT.git
cd ci_agent_robot
```

Build workspace:

```
colcon build
```

Source workspace:

```
source install/setup.bash
```

## Running Simulation

Launch simulation:

```
ros2 launch ci_agent_robot sim.launch.py
```

This will start:

* Gazebo world
* Robot model
* ROS bridge
* Telemetry recorder

## Nodes

### Telemetry Recorder

Records robot data for analysis.

Possible recorded topics:

* /odom
* /cmd_vel
* /tf

Run manually:

```
ros2 run ci_agent_robot telemetry_recorder
```

## Robot Description

Robot is defined using:

* URDF/Xacro model
* Differential drive base
* Simulation sensors (expandable)

Files:

```
urdf/robot.urdf.xacro
worlds/test_world.sdf
```

## Future Improvements

Planned upgrades:

* Autonomous patrol behavior
* Reinforcement learning navigation
* Coverage path planning
* SLAM integration
* ROS2 Nav2 integration
* Data logging for ML training

## Development Goals

This project is part of robotics development focusing on:

* ROS2 software architecture
* Simulation robotics
* Autonomous navigation
* AI robotics integration
* Telemetry data engineering

## Author

Maulana Mu'ammar

Robotics Engineer (Software + Hardware focus)

## License

MIT License
