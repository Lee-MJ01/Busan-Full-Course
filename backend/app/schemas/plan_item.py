from pydantic import BaseModel

class PlanItemRequest(BaseModel):
    titles: list[str]