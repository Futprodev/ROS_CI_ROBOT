# CI Agent Robot — ROS 2 Simulation Package

A ROS 2 mobile robot simulation designed for autonomous patrol and telemetry recording. Built to integrate with the CI Agent validation pipeline — the robot runs a 90-second simulation and produces telemetry that the AI agent scores against performance constraints.

---

## How It Fits Into the Pipeline

```
This repo (robot code)           ci-agent repo (validation)
       │                                   │
       └── PR opened ──────────────────────┤
                                           ├── runs simulation
                                           ├── records telemetry
                                           ├── scores constraints
                                           └── Gemini posts APPROVED/REJECTED on PR
```

---

## Project Structure

```
src/ci_agent_robot/
├── ci_agent_robot/
│   ├── patrol_node.py          ← drives robot at 50Hz (forward/turn pattern)
│   ├── telemetry_recorder.py   ← records metrics, writes /tmp/telemetry.json after 90s
│   └── collision_monitor.py    ← logs collision events from wall touch topics
├── launch/
│   └── sim.launch.py           ← launches Gazebo, bridge, RSP, spawn, patrol, telemetry
├── config/
│   └── gz_bridge.yaml          ← Gazebo ↔ ROS 2 topic bridge config
├── urdf/
│   ├── robot.urdf.xacro        ← robot description (diff drive, wheels, caster)
│   └── robot.sdf               ← converted SDF (generated via gz sdf -p)
├── worlds/
│   └── test_world.sdf          ← walled arena with contact sensors on all 4 walls
├── package.xml
├── setup.py
└── setup.cfg
```

---

## Robot Description

Differential drive mobile robot:

- Rectangular base (0.4 × 0.3 × 0.1m)
- Two driven wheels + front caster
- Diff drive plugin publishing `/cmd_vel`, `/odom`, `/tf`
- Bumper contact sensor on base link

---

## World

Walled arena (6m × 6m) with contact sensors on all four walls. Each wall publishes to its own topic when the robot touches it:

| Wall | Topic |
|------|-------|
| North | `/wall_north/touched` |
| South | `/wall_south/touched` |
| East | `/wall_east/touched` |
| West | `/wall_west/touched` |

Collision detection works via Gazebo's `TouchPlugin` — each wall detects when `ci_agent_robot` makes contact and publishes `std_msgs/Bool` to its topic, bridged to ROS 2.

---

## Telemetry Recording

`telemetry_recorder.py` runs for 90 seconds and records:

| Metric | Source |
|--------|--------|
| `collisions` | `/wall_*/touched` topics |
| `avg_cpu` | psutil CPU sampling (1Hz) |
| `avg_ram_mb` | psutil RAM sampling (1Hz) |
| `control_freq_hz` | Calculated from `/cmd_vel` timestamps |
| `transform_tree_stable` | Whether `/tf` has been received |

Output written to `/tmp/telemetry.json` on exit.

---

## Requirements

**System:**
- Ubuntu 24.04
- ROS 2 Jazzy
- Gazebo Harmonic

**ROS Dependencies:**
- rclpy
- geometry_msgs
- nav_msgs
- tf2_msgs
- ros_gz_bridge
- ros_gz_sim

```bash
rosdep install --from-paths src --ignore-src -r -y
```

---

## Build

```bash
source /opt/ros/jazzy/setup.bash
cd /ros2_ws
colcon build --packages-select ci_agent_robot
source install/setup.bash
```

---

## Running the Simulation

```bash
ros2 launch ci_agent_robot sim.launch.py
```

This starts in order (with timed delays):

1. Gazebo headless server (`-s -r`)
2. Robot state publisher (3s delay)
3. ROS-Gazebo bridge (4s delay)
4. Robot spawn from SDF (8s delay)
5. Telemetry recorder
6. Patrol node

---

## Monitoring

Open extra terminals with `docker exec -it ci_agent_dev bash`, then:

```bash
# Watch telemetry update live
watch -n 1 cat /tmp/telemetry.json

# Monitor control frequency
ros2 topic hz /cmd_vel

# Watch collision events
ros2 topic echo /wall_north/touched

# Check TF tree
ros2 run tf2_tools view_frames

# Check all active topics
ros2 topic list
```

---

## Patrol Behavior

`patrol_node.py` drives the robot in a repeating forward/turn pattern at 50Hz. This ensures:

- `control_freq_hz` stays at or above 50Hz in telemetry
- The robot explores the arena and has a chance of hitting walls (testing collision detection)

---

## Known Issues & Decisions

**Why SDF instead of URDF for spawning?**
Gazebo Harmonic drops `<gazebo>` sensor tags during URDF→SDF conversion when spawning via `robot_state_publisher` topic. Spawning from a pre-converted `.sdf` file is reliable.

**Why contact sensors on walls and not the robot?**
Gazebo Harmonic's `TouchPlugin` is designed to detect when a named target model touches the model it's attached to. Placing sensors on walls and targeting `ci_agent_robot` is the correct architecture per Gazebo documentation.

**Why TimerAction delays in launch file?**
Gazebo needs time to initialise before the bridge and spawn service are available. Without delays the bridge fails to connect and spawn fails silently.

---

## Future Improvements

- SLAM integration
- ROS 2 Nav2 autonomous navigation
- Coverage path planning
- Reinforcement learning navigation
- LiDAR / camera sensor addition
- Data logging for ML training

---

## Author

Maulana Mu'ammar — Robotics Engineer (Software + Hardware)

## License

MIT License