from typing import Any, Dict, List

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
