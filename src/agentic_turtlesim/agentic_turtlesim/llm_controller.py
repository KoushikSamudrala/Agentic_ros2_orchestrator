import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import json
import time

# LangChain Imports
from langchain_openrouter import ChatOpenRouter
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate

class AgenticController(Node):
    def __init__(self):
        super().__init__('agentic_controller')
        # 1. THE ROS2 CONNECTION
        # We publish to the exact topic the turtle listens to for movement.
        # '10' is the QoS history depth (queue size).
        self.publisher_ = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.get_logger().info('Agentic Controller Started. Connecting to Gemini...')
        # 2. THE AI CONNECTION
        # Initialize Gemini via LangChain. 
        # temperature=0 makes the AI deterministic (logical, not creative).
        #self.llm = ChatGoogleGenerativeAI(model="gemini-3.1-pro-preview", temperature=0)
        self.llm = ChatOpenRouter(model="openrouter/free", temperature=0)

        # 3. THE PROMPT ENGINEERING (The Magic)
        # We force the LLM to output structured JSON because Python/ROS2 cannot execute English.
        self.prompt_template = PromptTemplate.from_template(
            """You are an expert roboticist converting natural language into kinematic commands.
            Convert the following user command into a strict JSON array of movement actions.
            
            Rules:
            - "linear_x" is forward/backward speed (use 2.0 for standard forward, -2.0 for backward).
            - "angular_z" is rotation speed. THIS IS CRITICAL:
              * To turn LEFT (counter-clockwise), angular_z MUST BE POSITIVE (e.g., 1.5).
              * To turn RIGHT (clockwise), angular_z MUST BE NEGATIVE (e.g., -1.5).
            - "duration" is how long to execute the command in seconds.
            - Output ONLY valid JSON, no markdown formatting, no text, no explanations.
            
            Example Output: [{{"linear_x": 2.0, "angular_z": 0.0, "duration": 2.0}}]
            
            User Command: {user_text}"""
        ) 
    def execute_commands(self, commands_json):
        """This translates the AI's JSON into actual ROS2 physics."""
        try:
            # Parse the string from the LLM into a Python dictionary list
            actions = json.loads(commands_json)
            
            for action in actions:
                msg = Twist()
                # Safely extract values, defaulting to 0.0 if the AI missed something
                msg.linear.x = float(action.get('linear_x', 0.0))
                msg.angular.z = float(action.get('angular_z', 0.0))
                duration = float(action.get('duration', 1.0))
                
                self.get_logger().info(f"Executing: Linear: {msg.linear.x}, Angular: {msg.angular.z} for {duration}s")
                
                # --- THE HARDWARE CONTROL LOOP ---
                # In real robotics, you must send commands constantly (e.g., 10 times a second).
                # If a robot stops receiving messages, its safety systems trigger an emergency stop.
                end_time = time.time() + duration
                while time.time() < end_time:
                    self.publisher_.publish(msg)
                    time.sleep(0.1) # Sleep for 100ms (10 Hz publication rate)
                
                # Stop the robot completely before the next action in the array
                stop_msg = Twist()
                self.publisher_.publish(stop_msg)
                time.sleep(0.5) 

            self.get_logger().info("Sequence Complete! Awaiting next command...\n")
                
        except Exception as e:
            self.get_logger().error(f"Failed to parse or execute: {e}\nRaw AI output: {commands_json}")
    def listen_for_user(self):
        """The main loop waiting for your text input."""
        while rclpy.ok():
            # 1. Get input
            user_text = input("\nEnter a command (e.g., 'go forward then spin right', or 'quit'): ")
            if user_text.lower() == 'quit':
                break
            
            self.get_logger().info("AI is thinking...")
            
            # 2. Ask LangChain/Gemini
            prompt = self.prompt_template.format(user_text=user_text)
            response = self.llm.invoke(prompt)
            
            # 3. Clean the response (LLMs love to wrap JSON in markdown backticks)
            clean_json = response.content.replace('```json', '').replace('```', '').strip()
            
            # 4. Send to the motors
            self.execute_commands(clean_json)

def main(args=None):
    rclpy.init(args=args)
    node = AgenticController()
    
    try:
        node.listen_for_user()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
