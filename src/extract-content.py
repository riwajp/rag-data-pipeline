import os
from pathlib import Path

from docling.document_converter import DocumentConverter

INPUT_DIR = Path("/home/riwaj/Desktop/Work/FOA Project/data-pipeline/raw-files")
EXTRACTED_DIR = Path(
    "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/extracted-files"
)

HTML_DIR = EXTRACTED_DIR / "html"
MD_DIR = EXTRACTED_DIR / "markdown"
LOG_FILE = EXTRACTED_DIR / "extracted-files.txt"

SUPPORTED_EXTS = {".pdf", ".docx", ".doc", ".pptx", ".ppt", ".png"}

converter = DocumentConverter()


def load_parsed_files():
    if not LOG_FILE.exists():
        return set()

    with open(LOG_FILE, "r", encoding="utf-8") as f:
        return set(line.strip() for line in f.readlines())


def append_parsed_file(path: Path):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(str(path) + "\n")


def extract_docs():
    parsed_files = load_parsed_files()
    file_paths = []

    for root, dirs, files in os.walk(INPUT_DIR):
        for file in files:
            ext = Path(file).suffix.lower()
            full_path = Path(root) / file

            if ext in SUPPORTED_EXTS:
                # skip if already processed
                if str(full_path) in parsed_files:
                    print(f"Skipping (already parsed): {full_path}")
                    continue

                file_paths.append(full_path)

    print(f"Found {len(file_paths)} new files to process")
    results = converter.convert_all([str(p) for p in file_paths], raises_on_error=False)

    for file_path, result in zip(file_paths, results):
        relative = file_path.relative_to(INPUT_DIR)

        try:
            doc = result.document

            # Save HTML
            out_html_path = HTML_DIR / relative.with_suffix(".html")
            out_html_path.parent.mkdir(parents=True, exist_ok=True)
            out_html_path.write_text(doc.export_to_html(), encoding="utf-8")

            # Save Markdown
            out_md_path = MD_DIR / relative.with_suffix(".md")
            out_md_path.parent.mkdir(parents=True, exist_ok=True)
            out_md_path.write_text(doc.export_to_markdown(), encoding="utf-8")

            print(f"Extracted: {relative}")

            # Mark as parsed
            append_parsed_file(file_path)

        except Exception as e:
            print(f"Failed extraction: {relative} : {e}")


if __name__ == "__main__":
    extract_docs()
