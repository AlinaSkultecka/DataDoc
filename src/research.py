import requests
import time
import requests
import pandas as pd
import re
import xml.etree.ElementTree as ET

# NCBI API endpoint
PMC_SEARCH_URL = (
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
)
PMC_SUMMARY_URL = (
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
)
PMC_FETCH_URL = (
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
)

# Reusable HTTP session
SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "DataDoc/1.0 (research project)"
})


def pmc_esearch(
    query: str,
    retmax: int = 100,
    sort: str = "relevance",
    mindate: str = "2010",
    maxdate: str = "2027"
) -> list[str]:
    """Search PubMed Central and return a list of article IDs."""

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

    response = SESSION.get(
        PMC_SEARCH_URL,
        params=params,
        timeout=60
    )

    response.raise_for_status()

    return response.json().get(
        "esearchresult", {}
    ).get("idlist", [])


def _chunks(items: list, size: int):
    """Split a list into smaller batches."""

    for i in range(0, len(items), size):
        yield items[i:i + size]


def pmc_esummary(
    pmc_ids: list[str],
    chunk_size: int = 200,
    sleep_s: float = 0.34
) -> pd.DataFrame:
    """Retrieve article metadata from PubMed Central."""

    columns = [
        "pmc_id",
        "pmcid",
        "title",
        "pubdate",
        "journal",
        "authors",
        "url",
    ]

    if not pmc_ids:
        return pd.DataFrame(columns=columns)

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    rows = []
    pmc_ids = [str(pmc_id) for pmc_id in pmc_ids]

    # Process article IDs in batches
    for batch in _chunks(pmc_ids, chunk_size):

        params = {
            "db": "pmc",
            "id": ",".join(batch),
            "retmode": "json",
        }

        response = SESSION.get(
            PMC_SUMMARY_URL,
            params=params,
            timeout=60
        )

        response.raise_for_status()
        result = response.json().get("result", {})

        # Extract metadata for each article
        for pmc_id in batch:
            item = result.get(pmc_id, {})

            if not item:
                continue

            authors = ", ".join(
                author["name"]
                for author in item.get("authors", [])
                if author.get("name")
            )

            pmcid = f"PMC{pmc_id}"

            for article_id in item.get("articleids", []):
                if article_id.get("idtype") == "pmcid":
                    pmcid = article_id.get("value") or pmcid
                    break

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
                "url": (
                    f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/"
                ),
            })

        # Avoid sending requests too quickly
        time.sleep(sleep_s)

    return pd.DataFrame(rows, columns=columns)


def _clean_ws(text: str) -> str:
    """Remove unnecessary whitespace from text."""

    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()



def fetch_pmc_abstract(pmcid: str) -> str:
    """Retrieve an article abstract from PubMed Central."""

    pmcid = pmcid.strip().upper()

    # Remove the PMC prefix
    pmc_numeric = pmcid.removeprefix("PMC")

    if not pmc_numeric.isdigit():
        raise ValueError("Invalid PMC article ID")

    params = {
        "db": "pmc",
        "id": pmc_numeric,
        "retmode": "xml",
    }

    # Retrieve article XML
    response = SESSION.get(
        PMC_FETCH_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    # Parse the XML response
    root = ET.fromstring(response.text)

    abstract_nodes = root.findall(".//abstract")
    abstract_nodes.extend(
        root.findall(".//trans-abstract")
    )

    parts = []

    # Extract abstract paragraphs
    for node in abstract_nodes:
        paragraphs = node.findall(".//p")

        for paragraph in paragraphs or [node]:
            text = "".join(paragraph.itertext())
            text = _clean_ws(text)

            if text:
                parts.append(text)

    # Remove duplicates while preserving order
    unique_parts = list(dict.fromkeys(parts))

    return "\n\n".join(unique_parts)
