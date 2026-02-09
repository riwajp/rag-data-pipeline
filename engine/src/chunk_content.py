from typing import Any, Dict, List, Optional

MAX_CHUNK_SIZE = 500  # max words per chunk


def chunk_sections(
    sections: List[Dict[str, Any]], parent_heading: str = "", file_rel_path: str = ""
) -> List[Dict[str, Any]]:
    """
    Recursively split sectioned JSON content into word-based chunks.

    Args:
        sections: List of sections loaded from JSON.
        parent_heading: Heading path from parent sections (used for context).
        file_rel_path: Optional relative file path (included in each chunk).

    Returns:
        List of chunks, each a dict with keys:
        {
            "heading": "Parent // Child",
            "content": "chunk text...",
            "path": file_rel_path
        }
    """

    chunks = []

    for section in sections:
        heading = section.get("heading", "")
        if parent_heading:
            heading = f"{parent_heading} // {heading}"

        for item in section.get("content", []):
            if isinstance(item, str):
                words = item.split()
                for start in range(0, len(words), MAX_CHUNK_SIZE):
                    chunks.append(
                        {
                            "heading": heading,
                            "content": " ".join(words[start : start + MAX_CHUNK_SIZE]),
                            "path": file_rel_path,
                        }
                    )
            elif isinstance(item, dict):
                # recursively process nested sections
                chunks.extend(
                    chunk_sections(
                        [item], parent_heading=heading, file_rel_path=file_rel_path
                    )
                )

    return chunks


def chunk_fixed_size(
    md_content: str,
    chunk_size: int,
    overlap_size: int,
    chunk_meta: Optional[Dict] = None,
) -> List[Dict]:
    """
    Split markdown content into fixed-size overlapping chunks
    where a token is defined as a word.

    Args:
        md_content (str): Markdown text
        chunk_size (int): Number of words per chunk
        overlap_size (int): Number of overlapping words
        chunk_meta (dict, optional): Metadata to attach to each chunk

    Returns:
        List[Dict]: List of chunk dictionaries
    """

    if overlap_size >= chunk_size:
        raise ValueError("overlap_size must be smaller than chunk_size")

    words = md_content.split()
    total_words = len(words)

    chunks = []
    start = 0

    while start < total_words:
        end = start + chunk_size
        chunk_words = words[start:end]
        chunk_text = " ".join(chunk_words)

        if chunk_meta:
            chunk = dict(chunk_meta)  # shallow copy
            chunk["text"] = chunk_text
        else:
            chunk = {"text": chunk_text}

        chunks.append(chunk)

        start += chunk_size - overlap_size

    return chunks
