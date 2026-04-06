import os
import requests
import json

# Set your GEMINI_API_KEY in your terminal before running!
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("Warning: Missing GEMINI_API_KEY. Set it via `export GEMINI_API_KEY='...'`")
    exit(1)

# Direct Gemini REST API Endpoint
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
BASE_URL = "http://localhost:7860"

def solve_task(task_level: str):
    print(f"\n{'='*50}\nStarting Task: {task_level.upper()}\n{'='*50}")
    
    # 1. Reset Environment
    res = requests.post(f"{BASE_URL}/reset", json={"task_level": task_level})
    obs = res.json()["observation"]
    
    for step in range(5): # Max 5 steps per task
        print(f"\n--- Step {step+1} ---")
        
        system_prompt = """
        You are a Senior Security Auditor and Code Reviewer.
        Review the git diff and linter output carefully. 
        If you find a bug or security issue, first use `add_comment` with the exact `line_number` to explain the issue.
        In the next step, use `request_changes` to finalize the review.
        
        Respond ONLY with a valid JSON object matching this schema:
        {
            "action_type": "add_comment" | "approve" | "request_changes",
            "line_number": <int or null>,
            "comment_text": "<string or null>"
        }
        """
        
        # Combine the instructions with the current environment observation
        full_prompt = f"{system_prompt}\n\nObservation:\n{json.dumps(obs, indent=2)}"
        
        # 2. Query Agent using Direct Gemini REST API
        payload = {
            "contents": [{"parts": [{"text": full_prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"}
        }
        
        response = requests.post(GEMINI_URL, json=payload)
        
        try:
            response_data = response.json()
            action_text = response_data["candidates"][0]["content"]["parts"][0]["text"]
            action = json.loads(action_text)
        except Exception as e:
            print(f"API Error: {response.text}")
            break
            
        print(f"Agent Action: {action}")
        
        # 3. Take Step in Environment
        step_res = requests.post(f"{BASE_URL}/step", json=action).json()
        obs = step_res["observation"]
        reward = step_res["reward"]
        done = step_res["done"]
        info = step_res["info"]
        
        print(f"System Message: {obs['system_message']}")
        print(f"Reward: {reward:.2f} | Done: {done}")
        
        if done:
            print(f"\n✅ Task completed! Final Grader Score: {info['score']:.2f} / 1.00")
            break

if __name__ == "__main__":
    solve_task("easy")
    solve_task("medium")
    solve_task("hard")