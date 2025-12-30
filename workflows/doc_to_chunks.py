from pathlib import Path

from src.chunk_content import chunk_sections
from src.enhance_content import openai_enhancer
from src.extract_content import docling_extractor, openai_images_to_markdown
from src.merge_chunks import merge_chunks
from src.transform_content import md_to_section_tree
from src.utils.files import write_json
from src.utils.pdf_to_image import pdf_to_images


def process_document(
    input_file: Path,
    use_vlm: str = "image_pages",  # 'image_pages' | 'all_pages' | 'no_use'
):
    assert use_vlm in {"image_pages", "all_pages", "no_use"}, "Invalid use_vlm option"

    tokens = 0

    # ---- Extract using Docling ----
    docling_extract = docling_extractor(input_file)

    if not docling_extract:
        print("Extraction failed or unsupported file type.")
        return

    # ---- Decide which pages to send to VLM ----
    if use_vlm != "no_use":
        print("These pages have images:")
        img_pages = [
            p["page_number"] for p in docling_extract["pages"] if p.get("has_image")
        ]
        print(img_pages)

        for page in docling_extract["pages"]:
            should_process = False

            if use_vlm == "image_pages" and page.get("has_image"):
                should_process = True

            if use_vlm == "all_pages":
                should_process = True

            if not should_process:
                continue

            page_image_path = pdf_to_images(
                input_file,
                page["page_number"] + 1,
                page["page_number"] + 1,
            )

            response = openai_images_to_markdown(page_image_path)

            page["content"] = response["content"]
            tokens += response["tokens"]

    # ---- Combine content ----
    full_md_parts = []

    for page in docling_extract["pages"]:
        full_md_parts.append(page.get("content", ""))
        full_md_parts.append("\n\n")

    full_md = "".join(full_md_parts)

    # ---- Enhance final Markdown (only if not skipping) ----

    response = openai_enhancer(full_md)
    enhanced_md = response["content"]
    tokens += response["tokens"]

    print("Total tokens consumed for extraction and enhancing: ", tokens)

    sections = md_to_section_tree(enhanced_md)
    chunks = chunk_sections(sections)
    merged_chunks = merge_chunks(chunks)

    write_json("merged_chunks.json", merged_chunks)

    print("Workflow complete!")


# Example usage
if __name__ == "__main__":
    process_document(
        input_file=Path(
            "/home/riwaj/Desktop/Work/FOA Project/data-pipeline-old/raw-files/FAO strategic framework/Data_01.pdf"
        ),
        use_vlm="image_pages",
    )
