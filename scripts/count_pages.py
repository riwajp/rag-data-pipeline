import os
from pathlib import Path

from PyPDF2 import PdfReader


def count_pdf_pages(input_dir):
    input_dir = Path(input_dir)
    total_pages = 0
    pdf_files = []

    for root, dirs, files in os.walk(input_dir):
        for file in files:
            if file.lower().endswith(".pdf"):
                pdf_path = Path(root) / file
                try:
                    reader = PdfReader(str(pdf_path))
                    num_pages = len(reader.pages)
                    total_pages += num_pages
                    pdf_files.append((pdf_path, num_pages))
                    print(f"{pdf_path}: {num_pages} pages")
                except Exception as e:
                    print(f"⚠ Failed to read {pdf_path}: {e}")

    print("\n----------------------------")
    print(f"Total PDF files found: {len(pdf_files)}")
    print(f"Total pages across all PDFs: {total_pages}")
    return pdf_files, total_pages


if __name__ == "__main__":
    folder = "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/data/FAO Darshak_Additional Materials"
    count_pdf_pages(folder)
