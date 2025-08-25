from pydantic import BaseModel

class RewriteRequest(BaseModel):
    text: str
    tone: str

class TaskStatus(BaseModel):
    status: str
    task_id: str = None
    result: str = None

class RewriteResponse(BaseModel):
    rewritten_text: str
