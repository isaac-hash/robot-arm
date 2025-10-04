import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node

def generate_launch_description():
    pkg_dir = get_package_share_directory('arm_pkg')
    urdf_file = os.path.join(pkg_dir, 'urdf', 'robot_arm.urdf.xacro')

    # Define the parameter that resolves the XACRO file
    robot_description = Command(['xacro ', urdf_file])

    # Start the robot state publisher with the resolved URDF
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        # Pass the Command substitution as the parameter value
        parameters=[{'robot_description': robot_description}]
    )

    # Start your Genesys node
    joint_state_publisher_node = Node(
        package='arm_pkg',
        executable='arm_pkg_node',
        name='arm_pkg_node',
        output='screen',
        emulate_tty=True
    )
    return LaunchDescription([
        robot_state_publisher_node,
        joint_state_publisher_node
    ])
