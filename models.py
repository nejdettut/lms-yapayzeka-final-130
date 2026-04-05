from pydantic import BaseModel
from typing import Optional

class CourseRequest(BaseModel):
    topic: str
    target_audience: str
    model_choice: str = "gemini"
    api_key: Optional[str] = ""

class CourseResponse(BaseModel):
    title: str
    content: str
