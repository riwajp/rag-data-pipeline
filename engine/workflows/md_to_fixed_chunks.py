import os

from engine.src.chunk_content import chunk_fixed_size
from engine.src.utils.files import read_json, read_markdown, write_json
from engine.src.utils.process_dir_recursive import process_dir_recursive

md_dir = "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/data/output/enhanced_md"
chunks_file = "fixed-chunks.json"

CHUNK_SIZE = 2000
OVERLAP_SIZE = 400


# initialize output file
write_json(chunks_file, [])


def processor(file_path):
    # skip non-markdown files
    if not file_path.lower().endswith(".md"):
        return
    md_content = read_markdown(file_path)

    chunk_meta = {
        "source": os.path.basename(file_path),
        "category": os.path.basename(file_path),
        "language": "en",
    }

    chunks = chunk_fixed_size(
        md_content=md_content,
        chunk_size=CHUNK_SIZE,
        overlap_size=OVERLAP_SIZE,
        chunk_meta=chunk_meta,
    )

    all_chunks = read_json(chunks_file)
    all_chunks.extend(chunks)

    write_json(chunks_file, all_chunks)


process_dir_recursive(md_dir, processor)
