import json
import os
from itertools import islice
from pathlib import Path
from threading import Lock

from dotenv import load_dotenv

# ✅ import your enhancer
from engine.src.enhance_content import openai_enhancer

load_dotenv()

# ---------------- CONFIG ----------------
INPUT_DIR = "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/data/output/md"
OUTPUT_DIR = (
    "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/data/output/enhanced_md"
)

BATCH_SIZE = 1
PROCESSED_LOG = (
    "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/processed_md_files.json"
)
# ----------------------------------------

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
    if Path(processed_log).exists():
        with open(processed_log, "r", encoding="utf-8") as f:
            return set(json.load(f))
    return set()


def save_processed_files(processed_list, output_file):
    with json_lock:
        if Path(output_file).exists():
            with open(output_file, "r", encoding="utf-8") as f:
                existing = set(json.load(f))
        else:
            existing = set()

        combined = existing.union(processed_list)

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(sorted(combined), f, indent=2)


def collect_md_files(input_dir, processed_set):
    input_dir = Path(input_dir)
    md_files = []

    for root, _, files in os.walk(input_dir):
        for file in files:
            if not file.lower().endswith(".md"):
                continue

            md_path = str(Path(root) / file)

            if md_path in processed_set:
                print(f"⏭ Already enhanced, skipping: {md_path}")
                continue

            md_files.append(md_path)

    return md_files


def enhance_md_files(input_dir, output_dir, processed_log):
    input_dir = Path(input_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    processed_set = load_processed_files(processed_log)
    print(f"📄 Loaded {len(processed_set)} already processed Markdown files")

    all_md_files = collect_md_files(input_dir, processed_set)

    if not all_md_files:
        print("✅ Nothing to process.")
        return

    processed_batch = []
    processed_count = 0

    for batch_num, batch in enumerate(
        batch_iterator(all_md_files, BATCH_SIZE), start=1
    ):
        print(f"\n--- Processing batch {batch_num}: {len(batch)} MD files ---")

        for md_path in batch:
            print(f"📝 Enhancing {md_path}")

            try:
                raw_md = Path(md_path).read_text(encoding="utf-8")

                result = openai_enhancer(raw_md)

                enhanced_md = result["content"]
                tokens = result["tokens"]

                # preserve directory structure
                rel_path = Path(md_path).relative_to(input_dir)
                out_file = output_dir / rel_path
                out_file.parent.mkdir(parents=True, exist_ok=True)

                out_file.write_text(enhanced_md, encoding="utf-8")

                print(f"✅ Done | tokens={tokens}")

                processed_batch.append(md_path)
                processed_count += 1

            except Exception as e:
                print(f"⚠ Failed to enhance {md_path}: {e}")

        if processed_batch:
            save_processed_files(processed_batch, processed_log)
            processed_batch.clear()

        print(f"✔ Total MD files processed so far: {processed_count}")

    print(f"\n🎉 All done. Total enhanced MD files: {processed_count}")
    print(f"📄 Processed file log saved to {processed_log}")


if __name__ == "__main__":
    enhance_md_files(INPUT_DIR, OUTPUT_DIR, PROCESSED_LOG)
