import re
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, BeforeValidator, field_validator


def normalize_pmcid(value):
    if not isinstance(value, str):
        raise ValueError("Invalid PMCID")
    value = value.strip().upper()
    if not re.fullmatch(r"PMC[0-9]{1,27}", value):
        raise ValueError("Invalid PMCID")
    return value


PMCID = Annotated[str, BeforeValidator(normalize_pmcid)]


class ArticleIngestionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pmcid: PMCID


class BatchIngestionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pmcids: list[PMCID] = Field(min_length=1, max_length=20)

    @field_validator("pmcids")
    @classmethod
    def deduplicate(cls, values):
        return list(dict.fromkeys(values))


class TopicIngestionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    query: str = Field(min_length=1, max_length=500)
    retmax: int = Field(default=5, ge=1, le=10, strict=True)


class ArticleIngestionResponse(BaseModel):
    pmcid: str
    status: Literal["indexed", "skipped", "failed"]
    chunk_count: int = Field(ge=0)
    namespace: str
    error: str | None = None


class BatchIngestionResponse(BaseModel):
    total: int
    indexed: int
    skipped: int
    failed: int
    chunks_indexed: int
    namespace: str
    articles: list[ArticleIngestionResponse]
