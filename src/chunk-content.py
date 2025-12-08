import json

MAX_CHUNK_SIZE = 150  # maximum words per chunk


def chunk_sections_by_words(sections, parent_heading=""):
    """
    Recursively chunk hierarchical sections by words.
    """
    chunks = []

    for section in sections:
        # Build combined heading
        heading = section["heading"]
        if parent_heading:
            heading = f"{parent_heading} // {heading}"

        for item in section.get("content", []):
            if isinstance(item, str):
                words = item.split()
                start = 0
                while start < len(words):
                    chunk_text = " ".join(words[start : start + MAX_CHUNK_SIZE])
                    chunks.append({"heading": heading, "content": chunk_text})
                    start += MAX_CHUNK_SIZE
            elif isinstance(item, dict):
                # Recursive call for nested sections
                chunks.extend(chunk_sections_by_words([item], parent_heading=heading))

    return chunks


# Example usage
if __name__ == "__main__":
    input_json = "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/sections.json"
    output_chunks_json = "./chunks_by_words.json"

    # Load hierarchical sections
    with open(input_json, "r", encoding="utf-8") as f:
        sections = json.load(f)

    # Generate chunks by words
    chunks = chunk_sections_by_words(sections)

    # Write chunks to file
    with open(output_chunks_json, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)

    print(f"Saved {len(chunks)} word-based chunks to {output_chunks_json}")
