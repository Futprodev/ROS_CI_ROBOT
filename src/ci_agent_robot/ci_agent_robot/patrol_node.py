import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class PatrolNode(Node):
    def __init__(self):
        super().__init__('patrol_node')

        self.declare_parameter('linear_speed', 0.7)
        self.declare_parameter('angular_speed', 0.7)
        self.declare_parameter('forward_distance', 0.5)
        self.declare_parameter('turn_duration', 0.7)
        self.declare_parameter('topic', '/cmd_vel')

        self.linear_speed = self.get_parameter('linear_speed').value
        self.angular_speed = self.get_parameter('angular_speed').value
        self.forawrd_distance = self.get_parameter('forward_distance').value
        self.turn_duration = self.get_parameter('turn_duration').value
        topic = self.get_parameter('topic').value
        
        self.publisher_ = self.create_publisher(Twist, topic, 50)

        self.state = 'forward'
        self.state_start = self.get_clock().now()

        self.timer = self.create_timer(0.1, self.timer_callback)

        self.get_logger().info(
            f'PatrolNode started → topic: {topic} | '
            f'linear: {self.linear_speed} m/s | angular: {self.angular_speed} rad/s'
        )

    def timer_callback(self):
        now = self.get_clock().now()
        elapsed = (now - self.state_start).nanoseconds * 1e-9

        twist = Twist()

        forward_duration = self.forawrd_distance / self.linear_speed

        if self.state == 'forward':
            if elapsed < forward_duration:
                twist.linear.x = self.linear_speed
            else: 
                self._switch_state('turn')
                return
            
        elif self.state == 'turn':
            if elapsed < self.turn_duration:
                twist.angular.z = self.angular_speed
            else:
                self._switch_state('forward')
                return
            
        self.publisher_.publish(twist)

    def _switch_state(self, new_state: str):
        self.get_logger().info(f'State: {self.state} → {new_state}')
        self.state = new_state
        self.state_start = self.get_clock().now()

    def stop_robot(self):
        self.publisher_.publish(Twist())
        self.get_logger().info('Robot Stopped')

def main(args=None):
    rclpy.init(args=args)
    node = PatrolNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.stop_robot()
        node.destroy_node()
        rclpy.shutdown()
 
 
if __name__ == '__main__':
        main()
    
