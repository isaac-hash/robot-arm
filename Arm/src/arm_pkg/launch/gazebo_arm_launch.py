import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, RegisterEventHandler, EmitEvent, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.substitutions import Command
from launch.event_handlers import OnProcessExit
# from gazebo_ros.actions import GazeboEvent

def generate_launch_description():
    pkg_dir = get_package_share_directory('arm_pkg')
    
    # --- File Paths ---
    urdf_file = os.path.join(pkg_dir, 'urdf', 'robot_arm.urdf.xacro')
    controller_params_file = os.path.join(pkg_dir, 'config', 'arm_controllers.yaml')
    
    # 1. Process the XACRO file 
    robot_description = Command(['xacro ', urdf_file, ' use_ros2_control:=true'])

    # 2. Launch Gazebo (using the standard empty world)
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')
        ]),
        launch_arguments={'world': 'empty.world'}.items()
    )

    # 3. Robot State Publisher (publishes TF)
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description}]
    )

    # 4. Spawn the robot in Gazebo
    spawn_entity = Node(
        package='gazebo_ros', 
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description',
                   '-entity', 'simple_arm',
                   '-robot_namespace', '/'], # Ensures no unnecessary namespace is added
        output='screen'
    )

    # --- CONTROLLER SPAWNERS (Now dependent on spawn_entity) ---
    
    # The spawner nodes must wait until the robot has been spawned.
    # We use RegisterEventHandler to trigger the spawners only AFTER 'spawn_entity' exits (successfully).
    
    # 5. Load the Joint State Broadcaster
    load_jsb = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster', '--controller-manager', '/controller_manager', '-p', controller_params_file],
        output='screen',
    )
    
    # 6. Load the Arm Controller (The main position controller)
    load_arm_controller = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['arm_controller', '--controller-manager', '/controller_manager', '-p', controller_params_file],
        output='screen',
    )
    
    # 7. Start the node that sends the initial movement goal
    # (Using the correct executable name 'controller_command_node')
    controller_command_node = Node(
        package='arm_pkg',
        executable='controller_command_node',
        output='screen'
    )

    return LaunchDescription([
        gazebo,
        robot_state_publisher_node,
        
        # 4. Spawn the robot
        spawn_entity,
        
        # 5 & 6. Register a handler to launch the controllers AFTER the robot is spawned
        RegisterEventHandler(
            event_handler=OnProcessExit(
                target_action=spawn_entity,
                on_exit=[
                    # Wait slightly for the controller manager service to become available inside gzserver
                    TimerAction(
                        period=2.0,
                        actions=[
                            load_jsb,
                            load_arm_controller,
                            controller_command_node
                        ]
                    )
                ]
            )
        )
    ])