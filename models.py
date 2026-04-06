from pydantic import BaseModel, Field
from typing import List, Optional, Dict

class Action(BaseModel):
    action_type: str = Field(..., description="Must be: add_comment, approve, or request_changes")
    line_number: Optional[int] = None
    comment_text: Optional[str] = None

class ReviewObservation(BaseModel):
    file_path: str
    diff: str
    linter_output: str
    context: str
    system_message: str

class State(BaseModel):
    current_file_content: str
    comments_made: List[Dict]
    task_id: str
    steps: int