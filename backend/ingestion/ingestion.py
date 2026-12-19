import xml.etree.ElementTree as ET
from pathlib import Path

from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.settings import get_pinecone_namespace
from backend.research.research import SESSION
from backend.ingestion.preprocessing import remove_references
from backend.ingestion.registry import (
    register_article,
    update_article_status,
    is_article_indexed,
)

from backend.ingestion.metadata import (
    enrich_metadata_for_ingestion,
)

# Configuration
PMC_S3_URL = "https://pmc-oa-opendata.s3.amazonaws.com"

from backend.paths import BASE_DIR
PDF_DIR = BASE_DIR / "data" / "raw"


def oa_pdf_links_from_pmcid(pmcid: str) -> str | None:
    """Retrieve a PDF link from the PMC Cloud Service."""

    pmcid = pmcid.strip().upper()

    # Validate the article identifier
    if not pmcid.startswith("PMC") or not pmcid[3:].isdigit():
        raise ValueError("Invalid PMCID")

    # Find available article versions
    params = {
        "list-type": "2",
        "prefix": f"{pmcid}.",
        "delimiter": "/",
    }

    response = SESSION.get(
        PMC_S3_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    # Parse the XML response
    root = ET.fromstring(response.content)

    # Extract article versions
    versions = [
        node.text.rstrip("/")
        for node in root.findall(".//{*}CommonPrefixes/{*}Prefix")
        if node.text
    ]

    if not versions:
        return None

    # Select the latest article version
    latest_version = max(
        versions,
        key=lambda version: int(version.split(".")[-1])
    )

    # Retrieve article metadata
    metadata_url = (
        f"{PMC_S3_URL}/metadata/{latest_version}.json"
    )

    response = SESSION.get(
        metadata_url,
        timeout=30
    )

    response.raise_for_status()

    metadata = response.json()
    pdf_url = metadata.get("pdf_url")

    if not pdf_url:
        return None

    # Convert the S3 URL into an HTTPS URL
    return pdf_url.replace(
        "s3://pmc-oa-opendata/",
        f"{PMC_S3_URL}/",
        1
    )


def download_pdf(pmcid: str) -> Path | None:
    """Download a PMC article PDF or reuse an existing local file."""

    pmcid = pmcid.strip().upper()

    # Validate the article identifier
    if not pmcid.startswith("PMC") or not pmcid[3:].isdigit():
        raise ValueError("Invalid PMCID")

    # Create the download directory
    PDF_DIR.mkdir(parents=True, exist_ok=True)

    # Define the local file path
    file_path = PDF_DIR / f"{pmcid}.pdf"

    # Reuse an existing PDF
    if file_path.is_file():
        return file_path

    # Find the PDF URL only if needed
    pdf_url = oa_pdf_links_from_pmcid(pmcid)

    if not pdf_url:
        return None

    # Define a temporary file path
    temp_path = file_path.with_suffix(".pdf.part")

    try:
        # Download the PDF using streaming
        with SESSION.get(
            pdf_url,
            stream=True,
            timeout=60
        ) as response:

            response.raise_for_status()

            # Receive the file in smaller chunks
            chunks = response.iter_content(chunk_size=65536)
            first_chunk = next(chunks, b"")

            # Verify the PDF signature
            if not first_chunk.startswith(b"%PDF-"):
                raise ValueError("Downloaded file is not a PDF")

            # Save the file in binary mode
            with temp_path.open("wb") as file:
                file.write(first_chunk)

                for chunk in chunks:
                    if chunk:
                        file.write(chunk)

        # Rename the completed file
        temp_path.replace(file_path)

    finally:
        # Remove any incomplete download
        temp_path.unlink(missing_ok=True)

    return file_path



def extract_pdf_text(file_path: Path) -> list[Document]:
    """Extract text and metadata from each page of a PDF."""

    # Convert the input into a Path object
    file_path = Path(file_path)

    # Check that the file exists
    if not file_path.is_file():
        raise FileNotFoundError(
            f"PDF file not found: {file_path}"
        )

    # Validate the file extension
    if file_path.suffix.lower() != ".pdf":
        raise ValueError("File must be a PDF")

    pages = []
    with file_path.open("rb") as stream:
        reader = PdfReader(stream)
        labels = reader.page_labels
        for index, page in enumerate(reader.pages):
            text = (page.extract_text() or "").strip()
            if text:
                pages.append(Document(page_content=text, metadata={
                    "source": str(file_path), "pmcid": file_path.stem,
                    "page": index, "page_label": labels[index],
                    "total_pages": len(reader.pages),
                }))

    return pages



def chunk_documents(
    documents: list[Document],
    chunk_size: int = 1000,
    chunk_overlap: int = 200
) -> list[Document]:
    """Split documents into smaller chunks for RAG."""

    # Validate chunk size
    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    # Validate overlap
    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "Chunk overlap must be between 0 and chunk size"
        )

    # Handle empty documents
    if not documents:
        return []

    # Initialize the text splitter
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        add_start_index=True
    )

    # Split documents into smaller chunks
    chunks = splitter.split_documents(documents)

    # Add a chunk index to the metadata
    for index, chunk in enumerate(chunks):
        chunk.metadata["chunk_index"] = index

    return chunks



def normalize_metadata(
    documents: list[Document]
) -> list[Document]:
    """Keep only metadata relevant to scientific retrieval."""

    normalized_documents = []

    for document in documents:

        metadata = document.metadata
        pmcid = metadata.get("pmcid", "")

        # Create a consistent metadata structure
        clean_metadata = {
            "pmcid": pmcid,
            "doi": metadata.get("doi") or "",
            "page": metadata.get("page", 0),
            "page_label": metadata.get("page_label", ""),
            "total_pages": metadata.get("total_pages", 0),
            "chunk_index": metadata.get("chunk_index", 0),
            "start_index": metadata.get("start_index", 0),
            "source": (
                f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/"
            ),
        }

        # Create a new document with clean metadata
        normalized_document = Document(
            page_content=document.page_content,
            metadata=clean_metadata
        )

        normalized_documents.append(normalized_document)

    return normalized_documents



def ingest_article(
    pmcid: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
    namespace: str | None = None,
) -> list[Document]:
    """Download, preprocess and register a PMC article."""

    pmcid = pmcid.strip().upper()

    if namespace is None:
        namespace = get_pinecone_namespace()

    # Register the article in SQL Server.
    register_article(pmcid)

    # Skip articles already indexed in this namespace.
    if is_article_indexed(pmcid, namespace):
        return []

    # Enrich bibliographic metadata.
    # Provider failures must not block ingestion.
    enrich_metadata_for_ingestion(pmcid)

    try:
        # Download or reuse an existing PDF.
        file_path = download_pdf(pmcid)

        if file_path is None:
            update_article_status(
                pmcid,
                "failed",
                error_message="PDF is not available",
            )
            return []

        # Store a relative path for portability.
        relative_path = (
            file_path.relative_to(BASE_DIR).as_posix()
        )

        update_article_status(
            pmcid,
            "downloaded",
            pdf_path=relative_path,
            chunk_count=0,
        )

        # Extract text from the PDF.
        pages = extract_pdf_text(file_path)

        if not pages:
            update_article_status(
                pmcid,
                "failed",
                error_message="No text extracted from PDF",
            )
            return []

        # Remove bibliography before chunking.
        cleaned_pages = remove_references(pages)

        if not cleaned_pages:
            update_article_status(
                pmcid,
                "failed",
                error_message="No text after preprocessing",
            )
            return []

        # Split cleaned text into smaller chunks.
        chunks = chunk_documents(
            cleaned_pages,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

        # Prepare metadata for Pinecone.
        documents = normalize_metadata(chunks)

        if not documents:
            update_article_status(
                pmcid,
                "failed",
                error_message="No document chunks generated",
            )
            return []

        # Record successful processing.
        update_article_status(
            pmcid,
            "processed",
            chunk_count=len(documents),
        )

        return documents

    except Exception as error:

        update_article_status(
            pmcid,
            "failed",
            error_message=str(error),
        )

        raise
