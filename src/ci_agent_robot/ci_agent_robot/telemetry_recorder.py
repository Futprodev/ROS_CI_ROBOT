#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool
from tf2_msgs.msg import TFMessage
from geometry_msgs.msg import Twist
import psutil, json, time, sys

class TelemetryRecorder(Node):
    def __init__(self):
        super().__init__('telemetry_recorder')
        self.collisions = 0
        self.cpu_samples = []
        self.ram_samples = []
        self.control_timestamps = []
        self.tf_received = False

        # wall subscriber
        for wall in ['wall_north', 'wall_soutch', 'wall_east', 'wall_west']:
            self.create_subscription(
                Bool,
                f'/{wall}/touched',
                lambda msg, w=wall: self.collision_cb(msg, w),
                10 
            )

        self.create_subscription(TFMessage, '/tf', self.tf_cb, 10)
        self.create_subscription(Twist, '/cmd_vel', self.cmd_vel_cb, 10)

        self.create_timer(1.0, self.sample_system)
        self.create_timer(90.0, self.write_and_exit)

        self.get_logger().info('Telemetry recording - 90s')

    def collision_cb(self, msg, wall):
        if msg.data:
            self.collisions += 1
            self.get_logger().warn(f'Collision with {wall} - {self.collisions}')
    
    def tf_cb(self, msg):
        self.tf_received = True

    def cmd_vel_cb(self, msg):
        self.control_timestamps.append(time.time())

    def sample_system(self):
        self.cpu_samples.append(psutil.cpu_percent())
        self.ram_samples.append(psutil.virtual_memory().used / 1024 / 1024)
        self.get_logger().info(
            f'CPU: {self.cpu_samples[-1]}'
            f'RAM: {self.ram_samples [-1]}'
            f'Collisions: {self.collisions}'
        )

    def write_and_exit(self):
        if len(self.control_timestamps) > 1:
            intervals = [
                self.control_timestamps[i+1] - self.control_timestamps[i]
                for i in range(len(self.control_timestamps) - 1)
            ]
            avg_interval = sum(intervals) / len(intervals)
            control_freq = round(1.0 / avg_interval, 2) if avg_interval > 0 else 0.0
        else:
            control_freq = 0.0


        telemetry = {
            "collisions": self.collisions,
            "avg_cpu": round(sum(self.cpu_samples) / len(self.cpu_samples), 2) if self.cpu_samples else 0.0,
            "avg_ram_mb": round(sum(self.ram_samples) / len(self.ram_samples), 2) if self.ram_samples else 0.0,
            "control_freq_hz": control_freq,
            "transform_tree_stable": self.tf_received,
        }

        with open("/tmp/telemetry.json", "w" ) as f:
            json.dump(telemetry, f, indent=2)

        self.get_logger().info(f'Telemetry written: {json.dumps(telemetry, indent=2)}')
        sys.exit(0)

def main():
    rclpy.init()
    rclpy.spin(TelemetryRecorder())

if __name__ == '__main__':
    main()