import time
import re
import requests
import pandas as pd
import xml.etree.ElementTree as ET

from backend.agent.exceptions import ResearchProviderError


PMC_SEARCH_URL = (
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
)

PMC_SUMMARY_URL = (
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
)

PMC_FETCH_URL = (
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
)


SESSION = requests.Session()

SESSION.headers.update({
    "User-Agent": "DataDoc/1.0 (research project)"
})


def _request(
    url: str,
    params: dict,
    timeout: int = 60,
) -> requests.Response:
    """Execute a PMC request with consistent error handling."""

    try:
        response = SESSION.get(
            url,
            params=params,
            timeout=timeout,
        )

        response.raise_for_status()

        return response

    except requests.Timeout:
        raise ResearchProviderError(
            provider="pmc",
            message="Research request timed out",
        ) from None

    except requests.HTTPError as error:

        status_code = (
            error.response.status_code
            if error.response is not None
            else "unknown"
        )

        raise ResearchProviderError(
            provider="pmc",
            message=f"HTTP request failed: {status_code}",
        ) from None

    except requests.RequestException:
        raise ResearchProviderError(
            provider="pmc",
            message="Research request failed",
        ) from None


def _request_json(
    url: str,
    params: dict,
    timeout: int = 60,
) -> dict:
    """Retrieve and validate a JSON response from PMC."""

    response = _request(
        url=url,
        params=params,
        timeout=timeout,
    )

    try:
        data = response.json()

    except ValueError:
        raise ResearchProviderError(
            provider="pmc",
            message="Invalid JSON response",
        ) from None

    if not isinstance(data, dict):
        raise ResearchProviderError(
            provider="pmc",
            message="Invalid response format",
        )

    if data.get("error") or data.get("ERROR"):
        raise ResearchProviderError(
            provider="pmc",
            message="Research provider returned an error",
        )

    return data


def pmc_esearch(
    query: str,
    retmax: int = 100,
    sort: str = "relevance",
    mindate: str = "2010",
    maxdate: str = "2027",
) -> list[str]:
    """Search PubMed Central and return article IDs."""

    query = query.strip()

    if not query:
        raise ValueError("Search query cannot be empty")

    if retmax <= 0:
        raise ValueError("retmax must be positive")

    params = {
        "db": "pmc",
        "term": query,
        "retmax": retmax,
        "retmode": "json",
        "sort": sort,
        "datetype": "pdat",
        "mindate": mindate,
        "maxdate": maxdate,
    }

    data = _request_json(
        url=PMC_SEARCH_URL,
        params=params,
    )

    result = data.get("esearchresult")

    if not isinstance(result, dict):
        raise ResearchProviderError(
            provider="pmc",
            message="Invalid search response",
        )

    if result.get("error") or result.get("ERROR"):
        raise ResearchProviderError(
            provider="pmc",
            message="Research provider returned an error",
        )

    ids = result.get("idlist")

    if not isinstance(ids, list):
        raise ResearchProviderError(
            provider="pmc",
            message="Invalid article ID list",
        )

    if any(
        not isinstance(article_id, str)
        or not article_id.isdigit()
        for article_id in ids
    ):
        raise ResearchProviderError(
            provider="pmc",
            message="Invalid article ID list",
        )

    return ids


def _chunks(items: list, size: int):
    """Split a list into smaller batches."""

    for i in range(0, len(items), size):
        yield items[i:i + size]


def pmc_esummary(
    pmc_ids: list[str],
    chunk_size: int = 200,
    sleep_s: float = 0.34,
) -> pd.DataFrame:
    """Retrieve article metadata from PubMed Central."""

    columns = [
        "pmc_id",
        "pmcid",
        "title",
        "pubdate",
        "journal",
        "authors",
        "author_names",
        "doi",
        "url",
    ]

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    if sleep_s < 0:
        raise ValueError("Sleep duration cannot be negative")

    if not pmc_ids:
        return pd.DataFrame(columns=columns)

    pmc_ids = [
        str(pmc_id)
        for pmc_id in pmc_ids
    ]

    if any(not pmc_id.isdigit() for pmc_id in pmc_ids):
        raise ValueError("Invalid numeric PMC article ID")

    rows = []

    for batch in _chunks(pmc_ids, chunk_size):

        params = {
            "db": "pmc",
            "id": ",".join(batch),
            "retmode": "json",
        }

        data = _request_json(
            url=PMC_SUMMARY_URL,
            params=params,
        )

        result = data.get("result")

        if not isinstance(result, dict):
            raise ResearchProviderError(
                provider="pmc",
                message="Invalid summary response",
            )

        if result.get("error") or result.get("ERROR"):
            raise ResearchProviderError(
                provider="pmc",
                message="Research provider returned an error",
            )

        for pmc_id in batch:

            item = result.get(pmc_id)

            if item is None:
                continue

            if not isinstance(item, dict):
                raise ResearchProviderError(
                    provider="pmc",
                    message="Invalid article metadata",
                )

            if not item or item.get("error"):
                continue

            author_items = item.get("authors", [])
            article_ids = item.get("articleids", [])

            if (
                not isinstance(author_items, list)
                or not isinstance(article_ids, list)
                or any(
                    not isinstance(author, dict)
                    for author in author_items
                )
                or any(
                    not isinstance(article_id, dict)
                    for article_id in article_ids
                )
            ):
                raise ResearchProviderError(
                    provider="pmc",
                    message="Invalid article metadata",
                )

            author_names = [
                author["name"].strip()
                for author in author_items
                if isinstance(author.get("name"), str)
                and author["name"].strip()
            ]

            # Preserve the existing authors column.
            authors = ", ".join(author_names)

            pmcid = f"PMC{pmc_id}"
            doi = None

            for article_id in article_ids:

                id_type = article_id.get("idtype")
                value = article_id.get("value")

                if not isinstance(value, str):
                    continue

                value = value.strip()

                if not value:
                    continue

                if id_type == "pmcid":
                    pmcid = value.upper()

                elif id_type == "doi":
                    doi = value

            if not re.fullmatch(r"PMC[0-9]+", pmcid):
                raise ResearchProviderError(
                    provider="pmc",
                    message="Invalid article metadata",
                )

            rows.append({
                "pmc_id": pmc_id,
                "pmcid": pmcid,
                "title": item.get("title", ""),
                "pubdate": item.get("pubdate", ""),
                "journal": (
                    item.get("fulljournalname")
                    or item.get("source", "")
                ),
                "authors": authors,
                "author_names": author_names,
                "doi": doi,
                "url": (
                    f"https://pmc.ncbi.nlm.nih.gov/"
                    f"articles/{pmcid}/"
                ),
            })

        time.sleep(sleep_s)

    return pd.DataFrame(
        rows,
        columns=columns,
    )


def _clean_ws(text: str) -> str:
    """Remove unnecessary whitespace from text."""

    text = re.sub(r"[ \t\r\f\v]+", " ", text)

    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def fetch_pmc_abstract(pmcid: str) -> str:
    """Retrieve an article abstract from PubMed Central."""

    pmcid = pmcid.strip().upper()

    pmc_numeric = pmcid.removeprefix("PMC")

    if not pmc_numeric.isdigit():
        raise ValueError("Invalid PMC article ID")

    params = {
        "db": "pmc",
        "id": pmc_numeric,
        "retmode": "xml",
    }

    response = _request(
        url=PMC_FETCH_URL,
        params=params,
        timeout=30,
    )

    try:
        root = ET.fromstring(response.text)

    except ET.ParseError:
        raise ResearchProviderError(
            provider="pmc",
            message="Invalid XML response",
        ) from None

    # Detect error messages returned inside valid XML.
    if any(
        node.tag.rsplit("}", 1)[-1].lower() == "error"
        for node in root.iter()
    ):
        raise ResearchProviderError(
            provider="pmc",
            message="Research provider returned an error",
        )

    # Reject unexpected documents such as HTML error pages.
    root_tag = root.tag.rsplit("}", 1)[-1]

    if root_tag not in {"article", "pmc-articleset"}:
        raise ResearchProviderError(
            provider="pmc",
            message="Invalid article XML response",
        )

    abstract_nodes = root.findall(".//abstract")

    abstract_nodes.extend(
        root.findall(".//trans-abstract")
    )

    parts = []

    for node in abstract_nodes:

        paragraphs = node.findall(".//p")

        for paragraph in paragraphs or [node]:

            text = "".join(paragraph.itertext())

            text = _clean_ws(text)

            if text:
                parts.append(text)

    # Remove duplicates while preserving source order.
    unique_parts = list(dict.fromkeys(parts))

    return "\n\n".join(unique_parts)