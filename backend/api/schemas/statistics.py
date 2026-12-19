from pydantic import BaseModel
from backend.api.schemas.articles import ArticleStatus


class StatisticsResponse(BaseModel):
    total_articles: int
    articles_by_status: dict[ArticleStatus, int]
    namespace: str
    registered_chunks: int
    pinecone_vectors: int | None
    vector_count_matches: bool | None
