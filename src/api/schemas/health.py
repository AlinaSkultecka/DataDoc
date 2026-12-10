from typing import Literal
from pydantic import BaseModel

class HealthResponse(BaseModel):
    status: Literal["healthy"]

class LivenessResponse(BaseModel):
    status: Literal["alive"]

class ReadinessResponse(BaseModel):
    status: Literal["ready", "not_ready"]
    checks: dict[str, Literal["ready", "unavailable"]]

class ErrorResponse(BaseModel):
    detail: str
