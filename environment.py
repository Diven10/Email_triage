from typing import Tuple, Dict, Any
from models import Action, ReviewObservation, State

class CodeReviewEnv:
    def __init__(self):
        self.task_id = "easy"
        self.reset(self.task_id)

    def reset(self, task_id: str = "easy") -> ReviewObservation:
        self.task_id = task_id
        self.steps = 0
        self.done = False
        self.comments = []
        
        if task_id == "easy":
            # Syntax fix
            self.code = "def hello_world():\n    print('Hello' " # Missing closing parenthesis
            self.diff = "@@ -1,2 +1,2 @@\n-def hello_world():\n-    print('Hello')\n+def hello_world():\n+    print('Hello' "
            self.linter = "Line 2: SyntaxError: unexpected EOF while parsing"
            self.context = "This is a simple greeting function that was just updated."
        
        elif task_id == "medium":
            # Security vulnerability
            self.code = "import os\nAPI_KEY = 'sk-1234567890abcdef'\ndef fetch_data():\n    pass"
            self.diff = "@@ -1,2 +1,3 @@\n import os\n+API_KEY = 'sk-1234567890abcdef'\n def fetch_data():"
            self.linter = "All checks passed. No syntax errors."
            self.context = "A developer is adding a new feature to fetch external data."
            
        else: # hard
            # Logic error (off-by-one)
            self.code = "def find_index(arr, target):\n    for i in range(len(arr) + 1):\n        if arr[i] == target: return i"
            self.diff = "@@ -1,3 +1,3 @@\n def find_index(arr, target):\n-    for i in range(len(arr)):\n+    for i in range(len(arr) + 1):"
            self.linter = "All checks passed. No syntax errors."
            self.context = "Developer modified the array search bounds to fix a perceived bug."
            
        return self._get_obs("Review started. Analyze the diff and linter output.")

    def _get_obs(self, msg: str) -> ReviewObservation:
        return ReviewObservation(
            file_path="main.py",
            diff=self.diff,
            linter_output=self.linter,
            context=self.context,
            system_message=msg
        )

    def step(self, action: Action) -> Tuple[ReviewObservation, float, bool, Dict]:
        if self.done:
            return self._get_obs("Episode complete."), 0.0, True, {"score": self._grade("PENDING")}
            
        self.steps += 1
        reward = -0.05  # Small penalty per step to encourage efficiency
        
        if action.action_type == "add_comment":
            if action.line_number is None or not action.comment_text:
                return self._get_obs("Error: Comments require both line_number and comment_text."), -0.1, False, {"score": 0.0}
                
            self.comments.append({"line": action.line_number, "text": action.comment_text})
            msg = f"Comment added to line {action.line_number}."
            
            # Meaningful trajectory reward for commenting on the right line
            if self.task_id == "easy" and action.line_number == 2: reward += 0.3
            elif self.task_id == "medium" and action.line_number == 2: reward += 0.3
            elif self.task_id == "hard" and action.line_number == 2: reward += 0.3
            
            return self._get_obs(msg), reward, False, {"score": 0.0}

        elif action.action_type in ["approve", "request_changes"]:
            self.done = True
            final_score = self._grade(action.action_type)
            
            if final_score == 1.0:
                reward += 1.0 # Big reward for correct final action
                msg = f"PR Status updated to {action.action_type}. Good job."
            else:
                reward -= 0.5 # Penalty for bad merge/rejection
                msg = f"PR Status updated to {action.action_type}. Incorrect review."
                
            return self._get_obs(msg), reward, True, {"score": final_score}
            
        else:
            return self._get_obs("Invalid action_type"), -0.2, False, {"score": 0.0}

    def _grade(self, final_status: str) -> float:
        # Agent must request changes AND have left a relevant comment
        if final_status != "request_changes":
            return 0.0
            
        if self.task_id == "easy":
            has_correct_comment = any(c['line'] == 2 and "parenthesis" in c['text'].lower() for c in self.comments)
            return 1.0 if has_correct_comment else 0.5
            
        elif self.task_id == "medium":
            has_security_warning = any(c['line'] == 2 and ("key" in c['text'].lower() or "secret" in c['text'].lower() or "hardcode" in c['text'].lower()) for c in self.comments)
            return 1.0 if has_security_warning else 0.5

        elif self.task_id == "hard":
            has_logic_comment = any(c['line'] == 2 and ("range" in c['text'].lower() or "index" in c['text'].lower() or "bounds" in c['text'].lower()) for c in self.comments)
            return 1.0 if has_logic_comment else 0.5
            
        return 0.0

    def state(self) -> State:
        return State(
            current_file_content=self.code, 
            comments_made=self.comments, 
            task_id=self.task_id, 
            steps=self.steps
        )