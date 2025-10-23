#!/usr/bin/env python3

import paho.mqtt.client as mqtt
import json
import time
import sys


class FleetCloudSimulator:
    """Simulates a cloud service interacting with robot fleet"""
    
    def __init__(self, broker_host='localhost', broker_port=1883):
        self.client = mqtt.Client(client_id="cloud_simulator")
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        
        self.robot_data = {}
        self.message_count = 0
        
        print(f"Connecting to MQTT broker at {broker_host}:{broker_port}...")
        self.client.connect(broker_host, broker_port, keepalive=60)
        self.client.loop_start()
        
    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            print("✓ Connected to MQTT broker")
            # Subscribe to all robot data
            client.subscribe("fleet/+/odom", qos=0)
            client.subscribe("fleet/+/scan", qos=0)
            client.subscribe("fleet/+/battery", qos=0)
            client.subscribe("fleet/+/heartbeat", qos=1)
            print("✓ Subscribed to robot telemetry topics")
        else:
            print(f"✗ Connection failed with code: {rc}")
            
    def on_message(self, client, userdata, msg):
        """Process incoming robot data"""
        try:
            payload = json.loads(msg.payload.decode())
            robot_id = payload.get('robot_id', 'unknown')
            
            # Initialize robot data structure
            if robot_id not in self.robot_data:
                self.robot_data[robot_id] = {
                    'last_seen': 0,
                    'message_count': 0,
                    'position': None,
                    'battery': None
                }
            
            # Update robot data
            self.robot_data[robot_id]['last_seen'] = time.time()
            self.robot_data[robot_id]['message_count'] += 1
            
            # Extract specific data
            if 'odom' in msg.topic:
                pos = payload.get('position', {})
                self.robot_data[robot_id]['position'] = (
                    round(pos.get('x', 0), 2),
                    round(pos.get('y', 0), 2)
                )
                print(f"📍 {robot_id} position: {self.robot_data[robot_id]['position']}")
                
            elif 'battery' in msg.topic:
                self.robot_data[robot_id]['battery'] = round(payload.get('percentage', 0), 1)
                print(f"🔋 {robot_id} battery: {self.robot_data[robot_id]['battery']}%")
                
            elif 'scan' in msg.topic:
                num_points = payload.get('num_points', 0)
                print(f"📡 {robot_id} laser scan: {num_points} points")
                
            elif 'heartbeat' in msg.topic:
                status = payload.get('status', 'unknown')
                print(f"💓 {robot_id} heartbeat: {status}")
            
            self.message_count += 1
            
        except Exception as e:
            print(f"Error processing message: {e}")
    
    def send_velocity_command(self, robot_id, linear_x=0.0, angular_z=0.0):
        """Send velocity command to robot"""
        topic = f"fleet/{robot_id}/cmd_vel"
        payload = {
            "linear": {"x": linear_x, "y": 0.0, "z": 0.0},
            "angular": {"x": 0.0, "y": 0.0, "z": angular_z}
        }
        self.client.publish(topic, json.dumps(payload), qos=0)
        print(f"➡️  Sent cmd_vel to {robot_id}: linear.x={linear_x}, angular.z={angular_z}")
    
    def send_goal_pose(self, robot_id, x, y, theta=0.0):
        """Send navigation goal to robot"""
        topic = f"fleet/{robot_id}/goal_pose"
        payload = {
            "position": {"x": x, "y": y, "z": 0.0},
            "orientation": {"x": 0.0, "y": 0.0, "z": theta, "w": 1.0}
        }
        self.client.publish(topic, json.dumps(payload), qos=0)
        print(f"🎯 Sent goal_pose to {robot_id}: x={x}, y={y}")
    
    def emergency_stop(self, robot_id):
        """Send emergency stop command"""
        topic = f"fleet/{robot_id}/command"
        payload = {"command": "stop"}
        self.client.publish(topic, json.dumps(payload), qos=1)
        print(f"🛑 Sent EMERGENCY STOP to {robot_id}")
    
    def request_status(self, robot_id):
        """Request status update from robot"""
        topic = f"fleet/{robot_id}/command"
        payload = {"command": "status"}
        self.client.publish(topic, json.dumps(payload), qos=1)
        print(f"📊 Requested status from {robot_id}")
    
    def print_summary(self):
        """Print summary of connected robots"""
        print("\n" + "="*60)
        print("FLEET STATUS SUMMARY")
        print("="*60)
        print(f"Total messages received: {self.message_count}")
        print(f"Active robots: {len(self.robot_data)}")
        print()
        
        for robot_id, data in self.robot_data.items():
            age = time.time() - data['last_seen']
            status = "🟢 ONLINE" if age < 10 else "🔴 OFFLINE"
            print(f"{status} {robot_id}")
            print(f"  Position: {data['position']}")
            print(f"  Battery: {data['battery']}%")
            print(f"  Messages: {data['message_count']}")
            print(f"  Last seen: {age:.1f}s ago")
            print()
        print("="*60)
    
    def run_interactive_demo(self):
        """Interactive demo mode"""
        print("\n" + "="*60)
        print("INTERACTIVE CLOUD SIMULATOR")
        print("="*60)
        print("Commands:")
        print("  1 - Send forward velocity (0.5 m/s)")
        print("  2 - Send rotation (0.5 rad/s)")
        print("  3 - Send goal pose (2, 2)")
        print("  4 - Emergency stop")
        print("  5 - Request status")
        print("  s - Show fleet summary")
        print("  q - Quit")
        print("="*60)
        
        robot_id = input("\nEnter robot ID (default: robot_1): ").strip() or "robot_1"
        print(f"Controlling {robot_id}\n")
        
        while True:
            try:
                cmd = input(f"[{robot_id}]> ").strip().lower()
                
                if cmd == '1':
                    self.send_velocity_command(robot_id, linear_x=0.5, angular_z=0.0)
                elif cmd == '2':
                    self.send_velocity_command(robot_id, linear_x=0.0, angular_z=0.5)
                elif cmd == '3':
                    self.send_goal_pose(robot_id, x=2.0, y=2.0)
                elif cmd == '4':
                    self.emergency_stop(robot_id)
                elif cmd == '5':
                    self.request_status(robot_id)
                elif cmd == 's':
                    self.print_summary()
                elif cmd == 'q':
                    print("Exiting...")
                    break
                else:
                    print("Unknown command")
                    
            except KeyboardInterrupt:
                print("\nExiting...")
                break
    
    def run_automated_test(self):
        """Automated test sequence"""
        print("\n" + "="*60)
        print("AUTOMATED TEST SEQUENCE")
        print("="*60)
        
        robot_id = "robot_1"
        
        print("\n[Test 1/5] Waiting for robot connection...")
        time.sleep(3)
        
        if robot_id in self.robot_data:
            print(f"✓ {robot_id} is connected")
        else:
            print(f"✗ {robot_id} not detected. Make sure bridge is running!")
            return
        
        print("\n[Test 2/5] Sending forward velocity command...")
        self.send_velocity_command(robot_id, linear_x=0.3, angular_z=0.0)
        time.sleep(2)
        
        print("\n[Test 3/5] Sending rotation command...")
        self.send_velocity_command(robot_id, linear_x=0.0, angular_z=0.5)
        time.sleep(2)
        
        print("\n[Test 4/5] Sending navigation goal...")
        self.send_goal_pose(robot_id, x=2.0, y=2.0)
        time.sleep(2)
        
        print("\n[Test 5/5] Sending emergency stop...")
        self.emergency_stop(robot_id)
        time.sleep(2)
        
        print("\n[Test Complete] Generating summary...")
        time.sleep(1)
        self.print_summary()
        
        print("\n✓ All tests completed successfully!")
        print("Check that:")
        print("  - Robot received all commands")
        print("  - Telemetry data is being published")
        print("  - No errors in bridge logs")
    
    def cleanup(self):
        """Clean shutdown"""
        self.client.loop_stop()
        self.client.disconnect()


def main():
    """Main entry point"""
    print("="*60)
    print("ROS2-MQTT BRIDGE TEST SCRIPT")
    print("="*60)
    
    # Parse command line arguments
    mode = 'interactive'
    if len(sys.argv) > 1:
        mode = sys.argv[1].lower()
    
    if mode not in ['interactive', 'auto', 'monitor']:
        print("Usage: python3 test_bridge.py [interactive|auto|monitor]")
        print("  interactive - Manual command interface (default)")
        print("  auto        - Automated test sequence")
        print("  monitor     - Just monitor robot data")
        sys.exit(1)
    
    try:
        simulator = FleetCloudSimulator()
        
        # Give time for connection
        time.sleep(2)
        
        if mode == 'interactive':
            simulator.run_interactive_demo()
        elif mode == 'auto':
            simulator.run_automated_test()
        elif mode == 'monitor':
            print("\nMonitoring robot fleet... (Press Ctrl+C to stop)\n")
            try:
                while True:
                    time.sleep(10)
                    simulator.print_summary()
            except KeyboardInterrupt:
                print("\nStopping monitor...")
        
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
    except Exception as e:
        print(f"\nError: {e}")
    finally:
        if 'simulator' in locals():
            simulator.cleanup()
        print("\nTest script terminated.")


if __name__ == '__main__':
    main()