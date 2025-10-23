import rospy
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Pose

class RobotBroadcaster:
    def __init__(self, ):
        rospy.init_node('robot_broadcaster', anonymous=True)
        self.robot_id = rospy.get_param('~robot_id', 1)
        self.cmd_vel_sub = rospy.Subscriber('/cmd_vel', Twist, self.cmd_vel_callback)
        self.laser_scan_sub = rospy.Subscriber('/scan', LaserScan, self.laser_scan_callback)
        self.pose_sub = rospy.Subscriber('/pose', Pose, self.pose_callback)
        self.cmd_vel_pub = rospy.Publisher('/bridge_{robot_id}/cmd_vel', Twist, queue_size=10)
        self.laser_scan_pub = rospy.Publisher('/bridge_{robot_id}/scan', LaserScan, queue_size=10)
        self.pose_pub = rospy.Publisher('/bridge{robot_id}/pose', Pose, queue_size=10)

        self.current_cmd_vel = None
        self.current_laser_scan = None
        self.current_pose = None

        while not rospy.is_shutdown():
            self.broadcast_data()
            rospy.sleep(0.1)

    def cmd_vel_callback(self, msg):
        self.current_cmd_vel = msg
    
    def laser_scan_callback(self, msg):
        self.current_laser_scan = msg
    
    def pose_callback(self, msg):
        self.current_pose = msg
    
    def broadcast_data(self):
        if self.current_cmd_vel:
            self.cmd_vel_pub.publish(self.current_cmd_vel)
        if self.current_laser_scan:
            self.laser_scan_pub.publish(self.current_laser_scan)
        if self.current_pose:
            self.pose_pub.publish(self.current_pose)

    

