from pathlib import Path

from engine.src.extract_content import docling_extractor, openai_images_to_markdown
from engine.src.utils.pdf_to_image import pdf_to_images


def doc_to_md(
    input_file: Path,
    use_vlm: str = "image_pages",  # 'image_pages' | 'all_pages' | 'no_use'
) -> str:
    """
    Extracts content from a PDF or doc-like file and returns a single Markdown string.
    Optionally sends pages with images (or all pages) to VLM for enhanced Markdown.
    """
    assert use_vlm in {"image_pages", "all_pages", "no_use"}, "Invalid use_vlm option"

    tokens = 0

    # ---- Extract using Docling ----
    docling_extract = docling_extractor(input_file, use_vlm == "no_use")
    if not docling_extract:
        print(f"Extraction failed or unsupported file type: {input_file}")
        return ""

    # ---- Decide which pages to send to VLM ----
    if use_vlm != "no_use":
        print(f"Processing VLM pages for {input_file}")
        img_pages = [
            p["page_number"] for p in docling_extract["pages"] if p.get("has_image")
        ]
        print("Pages with images:", img_pages)

        for page in docling_extract["pages"]:
            should_process = False
            if use_vlm == "image_pages" and page.get("has_image"):
                should_process = True
            if use_vlm == "all_pages":
                should_process = True
            if not should_process:
                continue

            # Convert PDF page to image(s)
            page_image_path = pdf_to_images(
                input_file,
                page["page_number"] + 1,
                page["page_number"] + 1,
            )

            # Convert image(s) to markdown using VLM
            response = openai_images_to_markdown(page_image_path)
            page["content"] = response["content"]
            tokens += response["tokens"]

    # ---- Combine all pages content into one Markdown ----
    full_md_parts = [
        page.get("content", "") + "\n\n" for page in docling_extract["pages"]
    ]
    full_md = "".join(full_md_parts)

    print(f"Total tokens consumed for extraction and enhancing: {tokens}")

    return full_md


# Example usage
if __name__ == "__main__":
    md = doc_to_md(
        input_file=Path(
            "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/data/Session 2 - presentation.pdf"
        ),
        use_vlm="image_pages",
    )

    print("\n--- Markdown Output ---\n")
    print(md[:1000])  # print first 1000 chars as preview
