"""
drive_node.py

Publisher node for the drive package.
Publishes Twist velocity commands to the drive/velocity_command topic,
cycling through a simple movement sequence to simulate rover motion planning.
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


MOVEMENT_SEQUENCE = [
    (0.5, 0.0, 'forward'),
    (0.0, 0.5, 'turn left'),
    (0.5, 0.0, 'forward'),
    (0.0, -0.5, 'turn right'),
    (0.0, 0.0, 'stop'),
]

PUBLISH_RATE_HZ = 1.0
TOPIC_NAME = 'drive/velocity_command'


class DriveNode(Node):
    """
    Publishes velocity commands to the drive/velocity_command topic.

    Cycles through a predefined movement sequence, publishing one
    Twist message per second.
    """

    def __init__(self) -> None:
        super().__init__('drive_node')

        self._publisher = self.create_publisher(Twist, TOPIC_NAME, 10)
        self._timer = self.create_timer(1.0 / PUBLISH_RATE_HZ, self._publish_command)
        self._sequence_index = 0

        self.get_logger().info(
            f'Drive node started. Publishing to [{TOPIC_NAME}].'
        )

    def _publish_command(self) -> None:
        """Publish the next velocity command in the movement sequence."""
        linear_x, angular_z, label = MOVEMENT_SEQUENCE[self._sequence_index]

        msg = Twist()
        msg.linear.x = linear_x
        msg.angular.z = angular_z

        self._publisher.publish(msg)
        self.get_logger().info(
            f'Published command [{label}]: '
            f'linear.x={linear_x:.2f}, angular.z={angular_z:.2f}'
        )

        self._sequence_index = (self._sequence_index + 1) % len(MOVEMENT_SEQUENCE)


def main(args=None) -> None:
    """Entry point for the drive_node executable."""
    rclpy.init(args=args)
    node = DriveNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Drive node shutting down.')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
