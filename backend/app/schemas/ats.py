from pydantic import BaseModel
from typing import Optional, List
class ATSCompliance(BaseModel):
    score: int
    feedback: List[str]

# class FormattingCheck(BaseModel):
#     status: str
#     suggestion: str


class FormattingCheck(BaseModel):
    status: str
    suggestion: List[str]  # <-- change to List[str]
    formatting_issues: Optional[List[str]] = None