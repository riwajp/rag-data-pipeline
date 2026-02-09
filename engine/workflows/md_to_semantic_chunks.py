from engine.src.chunk_content import chunk_sections
from engine.src.transform_content import md_to_section_tree
from engine.src.utils.files import read_json, read_markdown, write_json
from engine.src.utils.process_dir_recursive import process_dir_recursive

md_dir = "/home/riwaj/Desktop/Work/FOA Project/data-pipeline-old/final-processed-files"
chunks_file = "semantic-chunks.json"


write_json(chunks_file, [])


def processor(file_path):
    # skip non-markdown files
    if not file_path.lower().endswith(".md"):
        return
    md_content = read_markdown(file_path)
    section_tree = md_to_section_tree(md_content)
    chunks = chunk_sections(section_tree)

    all_chunks = read_json(chunks_file)
    all_chunks.extend(chunks)

    write_json(chunks_file, all_chunks)


process_dir_recursive(md_dir, processor)
