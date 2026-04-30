# Agentic ROS2 Orchestrator (LLM to Kinematics)

**Author:** Koushik Samudrala  
**Environment:** Ubuntu 22.04 LTS / ROS2 Humble / Python 3.10

## Overview
This project demonstrates an advanced Human-Robot Interaction (HRI) interface by integrating a Large Language Model (Gemini 3.1 pro preview via LangChain) directly into a ROS2 middleware environment. It acts as an "Agentic Bridge," allowing users to control a simulated robotic entity using purely natural language.

Here is the demonstration of the robot working:

https://github.com/user-attachments/assets/447629e8-cce9-4024-bc39-b5982eb946cd

This was built to explore use cases for interacting and networked humanoids, bridging the gap between stochastic AI intent parsing and deterministic robotic control loops.

## Key Features
  * **Natural Language Processing:** Translates unstructured English commands (e.g., "Move forward then spin left") into structured JSON arrays.
  * **Prompt Guardrails:** Utilizes strict prompt engineering to ensure correct spatial reasoning (e.g., mapping "left" to positive angular Z velocity based on the Right-Hand Rule).
  * **Continuous Kinematic Control:** Implements a 10Hz ROS2 Publisher loop to safely maintain `geometry_msgs/Twist` velocity commands over specified durations, preventing safety lockouts.

## Setup and Execution

1. **Clone the repository:**
  
```bash
      mkdir -p ~/agentic_ws/src
      cd ~/agentic_ws/src
      git clone <YOUR_GITHUB_REPO_URL>
```

2. **Build the workspace:**

```bash
      cd ~/agentic_ws
      colcon build
      source install/setup.bash
 ```
  
 3. **Export your API Key:**
  
 ```bash
      export GOOGLE_API_KEY="your_api_key_here"
 ```

4. **Run the Simulation:**
    * **Terminal 1:** `ros2 run turtlesim turtlesim_node`
    * **Terminal 2:** `ros2 run agentic_turtlesim ai_driver`
