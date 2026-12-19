import re
import requests

from urllib.parse import urlparse

from backend.settings import get_required_env
from backend.agent.exceptions import ResearchProviderError


SERPAPI_URL = "https://serpapi.com/search.json"


def search_web(
    query: str,
    max_results: int = 10,
) -> list[dict]:
    """Search Google through SerpAPI."""

    query = query.strip()

    if not query:
        raise ValueError("Search query cannot be empty")

    if max_results <= 0:
        raise ValueError("max_results must be positive")

    try:
        api_key = get_required_env("SERPAPI_KEY")

    except ValueError:
        raise ResearchProviderError(
            provider="serpapi",
            message="Missing provider configuration",
        ) from None

    params = {
        "engine": "google",
        "q": query,
        "api_key": api_key,
        "num": max_results,
        "hl": "en",
    }

    try:
        response = requests.get(
            SERPAPI_URL,
            params=params,
            timeout=30,
        )

        response.raise_for_status()

    except requests.Timeout:
        raise ResearchProviderError(
            provider="serpapi",
            message="Search request timed out",
        ) from None

    except requests.HTTPError as error:

        status_code = (
            error.response.status_code
            if error.response is not None
            else "unknown"
        )

        raise ResearchProviderError(
            provider="serpapi",
            message=f"HTTP request failed: {status_code}",
        ) from None

    except requests.RequestException:
        raise ResearchProviderError(
            provider="serpapi",
            message="Search request failed",
        ) from None

    try:
        data = response.json()

    except ValueError:
        raise ResearchProviderError(
            provider="serpapi",
            message="Invalid JSON response",
        ) from None

    if not isinstance(data, dict):
        raise ResearchProviderError(
            provider="serpapi",
            message="Invalid response format",
        )

    if data.get("error"):
        raise ResearchProviderError(
            provider="serpapi",
            message="Search provider returned an error",
        )

    organic_results = data.get("organic_results", [])

    if not isinstance(organic_results, list):
        raise ResearchProviderError(
            provider="serpapi",
            message="Invalid organic results",
        )

    if any(
        not isinstance(item, dict)
        for item in organic_results
    ):
        raise ResearchProviderError(
            provider="serpapi",
            message="Invalid organic results",
        )

    results = []

    for item in organic_results:

        url = item.get("link")

        if not isinstance(url, str) or not url.strip():
            continue

        results.append({
            "title": item.get("title") or "",
            "url": url,
            "snippet": item.get("snippet") or "",
            "position": item.get("position"),
        })

        if len(results) >= max_results:
            break

    return results


def extract_pmcid(url: str) -> str | None:
    """Extract a PMCID from a supported scientific URL."""

    if not isinstance(url, str):
        return None

    try:
        parsed_url = urlparse(url)

        hostname = parsed_url.hostname

    except ValueError:
        return None

    if parsed_url.scheme != "https":
        return None

    path = parsed_url.path

    if hostname in {
        "pmc.ncbi.nlm.nih.gov",
        "www.ncbi.nlm.nih.gov",
    }:

        match = re.fullmatch(
            r"/(?:pmc/)?articles/(PMC\d+)/?",
            path,
            flags=re.IGNORECASE,
        )

        if match:
            return match.group(1).upper()

    elif hostname in {
        "europepmc.org",
        "www.europepmc.org",
    }:

        match = re.fullmatch(
            r"/article/pmc/(?:PMC)?(\d+)/?",
            path,
            flags=re.IGNORECASE,
        )

        if match:
            return f"PMC{match.group(1)}"

    return None


def discover_pmc_articles(
    query: str,
    max_results: int = 10,
    exclude_pmcids: set[str] | None = None,
) -> list[dict]:
    """Discover unique PMC articles through web search."""

    query = query.strip()

    if not query:
        raise ValueError("Search query cannot be empty")

    excluded = {
        pmcid.strip().upper()
        for pmcid in (exclude_pmcids or set())
    }

    web_query = f"{query} PMC"

    results = search_web(
        query=web_query,
        max_results=max_results,
    )

    discovered = []

    for result in results:

        pmcid = extract_pmcid(result["url"])

        if not pmcid:
            continue

        if pmcid in excluded:
            continue

        discovered.append({
            "pmcid": pmcid,
            "title": result["title"],
            "url": result["url"],
            "position": result["position"],
        })

        excluded.add(pmcid)

    return discovered