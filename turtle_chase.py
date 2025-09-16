#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from typing import Optional, Dict, Any
from turtlesim.srv import Spawn, Kill
from turtlesim.msg import Pose
from std_msgs.msg import Int32
import math
import random
from typing import Optional, Dict

class TurtleChase(Node):
    
    def __init__(self):
        super().__init__('turtle_chase')

        # state
        self.score: int = 0
        self.player_pose: Optional[Pose] = None
        self.enemy_positions: Dict[str, Optional[Pose]] = {}   # name -> Pose or None
        self.enemy_subscribers: Dict[str, Any] = {}

        self.spawn_client = self.create_client(Spawn, 'spawn')
        self.kill_client = self.create_client(Kill, 'kill')

       
        self.score_pub = self.create_publisher(Int32, '/score', 10)

       
        self.create_subscription(Pose, '/turtle1/pose', self.player_callback, 10)

      
        for i in range(1, 4):
            name = f'enemy{i}'
            self.enemy_positions[name] = None
            
            self.enemy_subscribers[name] = self.create_subscription(
                Pose, f'/{name}/pose', self.enemy_callback(name), 10
            )
            
            self.spawn_enemy(name)

        
        self.create_timer(0.1, self.check_collisions)

        self.get_logger().info('turtle_chase node started')

    def player_callback(self, msg: Pose):
        
        self.player_pose = msg

    def enemy_callback(self, name: str):
        
        def callback(msg: Pose):
            self.enemy_positions[name] = msg
        return callback

    # ---------------- services helpers ----------------
    def spawn_enemy(self, name: str):
       
       
        if not self.spawn_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for /spawn service...')

        req = Spawn.Request()
       
        req.x = random.uniform(1.0, 10.0)
        req.y = random.uniform(1.0, 10.0)
        req.theta = random.uniform(-3.14, 3.14)
        req.name = name

        future = self.spawn_client.call_async(req)

        def _spawn_done(fut):
            try:
                res = fut.result()
                
                self.get_logger().info(f"Spawned '{res.name}' at ({req.x:.2f}, {req.y:.2f})")
            except Exception as e:
                self.get_logger().error(f"Failed to spawn {name}: {e}")

        future.add_done_callback(lambda fut: _spawn_done(fut))

    def kill_enemy_and_respawn(self, name: str):
        
        if not self.kill_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for /kill service...')

        req = Kill.Request()
        req.name = name

        future = self.kill_client.call_async(req)

        def _kill_done(fut):
            try:
                fut.result()
                self.get_logger().info(f"Killed '{name}'")
            except Exception as e:
               
                self.get_logger().warning(f"Kill {name} failed or already dead: {e}")

           
            self.enemy_positions[name] = None

           
            self.spawn_enemy(name)

        future.add_done_callback(lambda fut: _kill_done(fut))

    # ---------------- utilities ----------------
    @staticmethod
    def find_distance(p1: Pose, p2: Pose) -> float:
        return math.hypot(p1.x - p2.x, p1.y - p2.y)

    # ---------------- main game logic ----------------
    def check_collisions(self):
        
        if self.player_pose is None:
           
            return

        for name, pose in list(self.enemy_positions.items()):
           
            if pose is None:
                continue

            dist = self.find_distance(self.player_pose, pose)
            
            if dist < 0.05:
                self.get_logger().info(f"Hit detected: {name} (dist={dist:.4f})")
                
                self.score += 1
                msg = Int32()
                msg.data = self.score
                self.score_pub.publish(msg)
                self.get_logger().info(f"Score: {self.score}")

               
                self.kill_enemy_and_respawn(name)

def main(args=None):
    rclpy.init(args=args)
    node = TurtleChase()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down turtle_chase (keyboard interrupt)')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
