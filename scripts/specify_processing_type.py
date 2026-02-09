import json
import os
from pathlib import Path
from threading import Lock

# Thread-safe JSON write
json_lock = Lock()

CHOICES = {"1": "no_use", "2": "image_pages", "3": "all_pages"}


def save_mapping(mapping, output_file):
    """Safely save mapping to JSON file."""
    with json_lock:
        if Path(output_file).exists():
            with open(output_file, "r", encoding="utf-8") as f:
                existing = json.load(f)
        else:
            existing = {}
        existing.update(mapping)
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(existing, f, indent=2)


def ask_user_for_processing(pdf_path):
    """Ask user what to do with this PDF using numeric choices."""
    print(f"\nProcessing PDF: {pdf_path}")
    print("Choose processing type:")
    print("1 = no_use")
    print("2 = image_pages")
    print("3 = all_pages")

    while True:
        choice = input("Enter choice [1/2/3]: ").strip()
        if choice in CHOICES:
            return CHOICES[choice]
        print("Invalid choice, please enter 1, 2, or 3.")


def process_pdfs_recursive(input_dir, output_json):
    input_dir = Path(input_dir)
    processed_count = 0

    for root, dirs, files in os.walk(input_dir):
        for file in files:
            if file.lower().endswith(".pdf"):
                pdf_path = str(Path(root) / file)

                # Ask user for processing type
                processing_type = ask_user_for_processing(pdf_path)

                # Save mapping immediately
                save_mapping({pdf_path: processing_type}, output_json)

                processed_count += 1
                print(f"✔ Processed {processed_count} PDFs so far.")

    print(f"\n✅ Done. Total PDFs processed: {processed_count}")
    print(f"📄 Mapping saved in {output_json}")


if __name__ == "__main__":
    INPUT_DIR = "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/data/FAO Darshak_Additional Materials"  # replace with your folder
    OUTPUT_JSON = "pdf_processing_types.json"

    process_pdfs_recursive(INPUT_DIR, OUTPUT_JSON)
