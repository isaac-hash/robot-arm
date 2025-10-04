# import rclpy
# from rclpy.node import Node
# import math
# from std_msgs.msg import Header
# from sensor_msgs.msg import JointState

# class JointStatePublisherNode(Node):
#     """A standard ROS 2 node to publish oscillating joint states."""

#     def __init__(self):
#         # 1. Standard Node initialization
#         super().__init__('simple_arm_state_publisher')
        
#         # 2. Standard Publisher creation
#         self.joint_state_publisher = self.create_publisher(
#             JointState, 
#             'joint_states', 
#             10
#         )
        
#         # 3. Standard Timer creation (publishes at 100 Hz)
#         self.timer = self.create_timer(0.01, self.publish_joint_states)
        
#         self.get_logger().info('Simple Joint State Publisher Node started.')

#     def publish_joint_states(self):
#         """Generates and publishes the JointState message."""
#         msg = JointState()
        
#         # This now uses the inherited self.get_clock() method, fixing the crash
#         msg.header.stamp = self.get_clock().now().to_msg()
        
#         msg.name = ['shoulder_joint', 'elbow_joint', 'wrist_joint']
        
#         # Simple test movement: oscillate each joint
#         time_sec = self.get_clock().now().nanoseconds / 1e9
#         shoulder_pos = math.sin(time_sec * 0.5)
#         elbow_pos = math.cos(time_sec * 0.5)
#         wrist_pos = math.sin(time_sec * 1.0) * 0.5  # Faster, smaller oscillation

        
#         msg.position = [shoulder_pos, elbow_pos, wrist_pos]
        
#         self.joint_state_publisher.publish(msg)

# def main(args=None):
#     rclpy.init(args=args)
#     node = JointStatePublisherNode()
#     try:
#         # Standard ROS 2 spin loop
#         rclpy.spin(node)
#     except KeyboardInterrupt:
#         pass
#     finally:
#         node.destroy_node()
#         rclpy.shutdown()

# if __name__ == '__main__':
#     main()


import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from trajectory_msgs.msg import JointTrajectoryPoint
from control_msgs.action import FollowJointTrajectory

class ControllerCommandNode(Node):
    def __init__(self):
        super().__init__('controller_command_node')
        self._action_client = ActionClient(
            self, 
            FollowJointTrajectory, 
            '/arm_controller/follow_joint_trajectory'
        )
        self.get_logger().info('Controller command node started.')
        
        # Wait for the action server (the controller) to be available
        self.get_logger().info('Waiting for action server...')
        self._action_client.wait_for_server()
        self.get_logger().info('Action server found. Sending goal.')
        
        # Send a goal after the server is ready
        self.send_goal()

    def send_goal(self):
        """Creates and sends a simple trajectory goal."""
        goal_msg = FollowJointTrajectory.Goal()
        
        # Must match the joints defined in the YAML file
        goal_msg.trajectory.joint_names = ['shoulder_joint', 'elbow_joint', 'wrist_joint']
        
        # Define a simple point (positions in radians)
        point = JointTrajectoryPoint()
        point.positions = [0.5, -0.7, 0.0] # [shoulder, elbow, wrist]
        point.time_from_start.sec = 2 # Reach this point in 2 seconds
        
        goal_msg.trajectory.points.append(point)

        self._send_goal_future = self._action_client.send_goal_async(goal_msg)
        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().error('Goal rejected by action server.')
            return

        self.get_logger().info('Goal accepted. Waiting for result...')

def main(args=None):
    rclpy.init(args=args)
    node = ControllerCommandNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()