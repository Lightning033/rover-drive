"""
controller_node.py

Subscriber node for the controller package.
Receives Twist velocity commands from the drive/velocity_command topic
and simulates the rover motor controller acting on them.

Tracks cumulative position using dead-reckoning to demonstrate
stateful command processing.
"""

import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


TOPIC_NAME = 'drive/velocity_command'
TIME_STEP_S = 1.0
MAX_LINEAR_SPEED = 1.0
MAX_ANGULAR_SPEED = 1.5


class ControllerNode(Node):
    """
    Subscribes to drive/velocity_command and simulates the rover motor controller.

    On each received command the node:
      - Validates the command against speed limits.
      - Logs the motor action it would take.
      - Updates a dead-reckoning estimate of position and heading.
    """

    def __init__(self) -> None:
        super().__init__('controller_node')

        self._subscription = self.create_subscription(
            Twist,
            TOPIC_NAME,
            self._command_callback,
            10,
        )

        self._x = 0.0
        self._y = 0.0
        self._heading = 0.0

        self.get_logger().info(
            f'Controller node started. Subscribed to [{TOPIC_NAME}].'
        )

    def _command_callback(self, msg: Twist) -> None:
        """Process an incoming velocity command."""
        linear_x = msg.linear.x
        angular_z = msg.angular.z

        if abs(linear_x) > MAX_LINEAR_SPEED:
            self.get_logger().warn(
                f'Linear speed {linear_x:.2f} m/s exceeds limit '
                f'({MAX_LINEAR_SPEED} m/s). Clamping.'
            )
            linear_x = math.copysign(MAX_LINEAR_SPEED, linear_x)

        if abs(angular_z) > MAX_ANGULAR_SPEED:
            self.get_logger().warn(
                f'Angular speed {angular_z:.2f} rad/s exceeds limit '
                f'({MAX_ANGULAR_SPEED} rad/s). Clamping.'
            )
            angular_z = math.copysign(MAX_ANGULAR_SPEED, angular_z)

        action = self._classify_action(linear_x, angular_z)
        self.get_logger().info(f'Received command -> action: [{action}]')

        self._update_position(linear_x, angular_z)

        self.get_logger().info(
            f'Estimated position: x={self._x:.3f} m, y={self._y:.3f} m, '
            f'heading={math.degrees(self._heading):.1f} deg'
        )

    def _classify_action(self, linear_x: float, angular_z: float) -> str:
        """Return a human-readable description of the commanded motion."""
        if linear_x == 0.0 and angular_z == 0.0:
            return 'stop'
        if linear_x > 0.0 and angular_z == 0.0:
            return 'drive forward'
        if linear_x < 0.0 and angular_z == 0.0:
            return 'drive backward'
        if linear_x == 0.0 and angular_z > 0.0:
            return 'turn left (CCW)'
        if linear_x == 0.0 and angular_z < 0.0:
            return 'turn right (CW)'
        return 'arc manoeuvre'

    def _update_position(self, linear_x: float, angular_z: float) -> None:
        """Update dead-reckoning position using Euler integration."""
        self._heading += angular_z * TIME_STEP_S
        self._x += linear_x * math.cos(self._heading) * TIME_STEP_S
        self._y += linear_x * math.sin(self._heading) * TIME_STEP_S


def main(args=None) -> None:
    """Entry point for the controller_node executable."""
    rclpy.init(args=args)
    node = ControllerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Controller node shutting down.')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
