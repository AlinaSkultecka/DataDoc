import logging
from backend.api.schemas.health import LivenessResponse, ReadinessResponse
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from backend.core.database import test_connection as check_database
from backend.rag.vector_store import get_namespace_count
from backend.settings import get_required_env

router = APIRouter(tags=["Health"])
logger = logging.getLogger(__name__)

@router.get("/health/live", response_model=LivenessResponse)
def live():
    return {"status": "alive"}

@router.get("/health/ready", response_model=ReadinessResponse, responses={503: {"model": ReadinessResponse, "description": "Dependency unavailable"}})
def ready():
    checks = {}
    def configuration():
        for name in ("OPENAI_API_KEY", "OPENAI_CHAT_MODEL", "PINECONE_NAMESPACE"):
            get_required_env(name)
    for name, check in (("configuration", configuration), ("database", check_database), ("pinecone", get_namespace_count)):
        try:
            check()
            checks[name] = "ready"
        except Exception:
            logger.warning("Readiness check failed: %s", name)
            checks[name] = "unavailable"
    ok = all(value == "ready" for value in checks.values())
    return JSONResponse(status_code=200 if ok else 503, content={"status": "ready" if ok else "not_ready", "checks": checks})
