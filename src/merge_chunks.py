from typing import Dict, List

MAX_WORDS = 500  # default maximum words per merged chunk


def word_count(text: str) -> int:
    """Return the number of words in a string."""
    return len(text.split())


def merge_chunks(chunks: List[Dict], max_words: int = MAX_WORDS) -> List[Dict]:
    """
    Merge consecutive chunks that share the same heading and path,
    while keeping each merged chunk under max_words.

    Args:
        chunks: List of chunk dicts with keys "heading", "content", "path".
        max_words: Maximum allowed words per merged chunk.

    Returns:
        List of merged chunks.
    """
    merged = []
    buffer = None

    for chunk in chunks:
        if buffer is None:
            buffer = chunk.copy()
            continue

        same_heading = buffer["heading"] == chunk["heading"]
        same_path = buffer["path"] == chunk["path"]

        if same_heading and same_path:
            combined_content = buffer["content"] + " " + chunk["content"]
            if word_count(combined_content) <= max_words:
                buffer["content"] = combined_content
                continue

        merged.append(buffer)
        buffer = chunk.copy()

    if buffer:
        merged.append(buffer)

    return merged
