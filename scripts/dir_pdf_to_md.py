import json
import os
from itertools import islice
from pathlib import Path
from threading import Lock

from dotenv import load_dotenv

# import your document processor
from engine.workflows.doc_to_md import doc_to_md

load_dotenv()

# ---------------- CONFIG ----------------
INPUT_DIR = "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/data/FAO Darshak_Additional Materials"
OUTPUT_DIR = "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/data/output/md"
MAPPING_JSON = (
    "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/pdf_processing_types.json"
)
BATCH_SIZE = 1
PROCESSED_LOG = (
    "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/processed_files.json"
)
# ----------------------------------------

# Thread-safe JSON write
json_lock = Lock()


def batch_iterator(iterator, batch_size):
    """Yield successive batches from an iterator."""
    it = iter(iterator)
    while True:
        batch = list(islice(it, batch_size))
        if not batch:
            break
        yield batch


def load_processed_files(processed_log):
    """Load already processed files from JSON."""
    if Path(processed_log).exists():
        with open(processed_log, "r", encoding="utf-8") as f:
            return set(json.load(f))
    return set()


def save_processed_files(processed_list, output_file):
    """Save the list of processed files to JSON."""
    with json_lock:
        if Path(output_file).exists():
            with open(output_file, "r", encoding="utf-8") as f:
                existing = set(json.load(f))
        else:
            existing = set()

        combined = existing.union(processed_list)

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(sorted(combined), f, indent=2)


def process_pdfs_from_json(input_dir, output_dir, mapping_json, processed_log):
    input_dir = Path(input_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Load mapping
    if not Path(mapping_json).exists():
        print(f"❌ Mapping JSON {mapping_json} does not exist!")
        return

    with open(mapping_json, "r", encoding="utf-8") as f:
        mapping = json.load(f)

    # Load already processed files
    processed_set = load_processed_files(processed_log)
    print(f"📄 Loaded {len(processed_set)} already processed PDFs")

    # Collect PDFs to process
    all_pdfs = []
    for root, _, files in os.walk(input_dir):
        for file in files:
            if not file.lower().endswith(".pdf"):
                continue

            pdf_path = str(Path(root) / file)

            if pdf_path not in mapping:
                print(f"⚠ PDF not in mapping, skipping: {pdf_path}")
                continue

            if pdf_path in processed_set:
                print(f"⏭ Already processed, skipping: {pdf_path}")
                continue

            print(f"{pdf_path} uses vlm for: {mapping[pdf_path]}")

            all_pdfs.append(pdf_path)

    if not all_pdfs:
        print("✅ Nothing to process. All PDFs are already done.")
        return

    processed_count = 0
    processed_files_batch = []

    # Process in batches
    for batch_num, batch in enumerate(batch_iterator(all_pdfs, BATCH_SIZE), start=1):
        print(f"\n--- Processing batch {batch_num}: {len(batch)} PDFs ---")

        for pdf_path in batch:
            use_vlm = mapping[pdf_path]
            print(f"📘 Processing {pdf_path} | use_vlm={use_vlm}")

            try:
                # Convert PDF to Markdown
                md_content = doc_to_md(Path(pdf_path), use_vlm=use_vlm)

                # Preserve directory structure
                rel_path = Path(pdf_path).relative_to(input_dir).with_suffix(".md")
                out_file = output_dir / rel_path
                out_file.parent.mkdir(parents=True, exist_ok=True)

                # Write output
                with open(out_file, "w", encoding="utf-8") as f:
                    f.write(md_content)

                processed_files_batch.append(pdf_path)
                processed_count += 1

            except Exception as e:
                print(f"⚠ Failed to process {pdf_path}: {e}")

        # Persist progress after each batch
        if processed_files_batch:
            save_processed_files(processed_files_batch, processed_log)
            processed_files_batch.clear()

        print(f"✔ Total PDFs processed so far: {processed_count}")

    print(f"\n✅ All done. Total PDFs processed this run: {processed_count}")
    print(f"📄 Processed file log saved to {processed_log}")


if __name__ == "__main__":
    process_pdfs_from_json(INPUT_DIR, OUTPUT_DIR, MAPPING_JSON, PROCESSED_LOG)
