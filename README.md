# Data Pipeline for RAG Systems

This repository provides a complete, modular data pipeline for Retrieval-Augmented Generation (RAG) systems. It automates the process of extracting, enhancing, chunking, embedding, and upserting content from a variety of document formats, making it ready for semantic search and retrieval.

## Pipeline Overview

The pipeline consists of the following main stages:

1. **Content Extraction**: Extracts structured text and metadata from documents (PDF, DOCX, PPTX, PNG, etc.).
2. **Content Enhancement**: Cleans and repairs extracted Markdown using LLMs (OpenAI, Gemini) to ensure structural and formatting quality.
3. **Semantic Chunking**: Splits enhanced content into semantically meaningful, size-limited chunks.
4. **Embedding**: Converts each chunk into a vector embedding using OpenAI models.
5. **Upserting**: Inserts the embeddings and metadata into a vector database (Pinecone) for efficient retrieval.

---

## Folder Organization

- `engine/` — Main pipeline logic and orchestration.
  - `engine/src/` — Core pipeline scripts:
    - `extract_content.py` — Extracts content and metadata from supported files using Docling and OpenAI VLMs into markdown format.
    - `enhance_content.py` — Enhances markdown structure and formatting using LLMs.
    - `transform_content.py` — Converts markdown to a hierarchical section tree, crucial for semantic chunking.
    - `chunk_content.py` — Splits sectioned content into word-limited chunks.
    - `merge_chunks.py` — Merges consecutive chunks for optimal size and context.
    - `ingest_content.py` — Embeds chunks and upserts them into Pinecone.
  - `engine/src/utils/` — Utility modules:
    - `embedder.py` — Handles embedding generation via OpenAI.
    - `files.py` — File I/O helpers for text, Markdown, HTML, and JSON.
    - `md_to_html.py` — Converts Markdown to HTML.
    - `pdf_to_image.py` — Converts PDF pages to images for VLM processing.
    - `process_dir_recursive.py` — Recursively processes directories with custom processors.
  - `engine/workflows/` — Workflow scripts (e.g., `doc_to_chunks.py` for end-to-end document processing).
  - `engine/data/`, `engine/images/`, `engine/outputs/` — Intermediate and output storage.

- `api/` — FastAPI application for serving pipeline functionality.
  - `main.py` — Exposes `/process` endpoint for PDF uploads and chunk generation.

- `scripts/` — Standalone utility scripts for batch processing and maintenance.
  - `count_pages.py`, `dir_md_enhance.py`, `dir_pdf_to_md.py`, `pinecone_clean.py`, `specify_processing_type.py` — Various helpers for document processing and database management.

- `uploads/` — Temporary storage for uploaded files via API.

- `data/` — Example or input data files.

- `images/` — Image assets or outputs.

- Root files:
  - `pyproject.toml` — Dependency and environment specification.
  - `.env` — (optional) Environment variables for API keys.
  - Various `.json` files — Intermediate and processed chunk outputs.

---

## Dependencies & Environment Setup

- Python >= 3.13 required.
- All dependencies are listed in `pyproject.toml`. Key packages:
  - `openai`, `google-genai`, `pinecone`, `docling`, `pdf2image`, `markdown`, `beautifulsoup4`, `markdownify`, `fastapi`, `uvicorn`, etc.
- Install dependencies:

  ```
  pip install -r requirements.txt
  ```

  or

  ```
  pip install .  # if using pyproject.toml
  ```

- Set environment variables (in `.env` or your shell):
  ```
  OPENAI_API_KEY=your_openai_key
  PINECONE_API_KEY=your_pinecone_key
  ```

---

## Running Instructions

### 1. Run the FastAPI Server

The API exposes a `/process` endpoint for PDF uploads and chunk generation.

```bash
uvicorn api.main:app --reload
```

- Upload a PDF via POST to `/process` to trigger the pipeline.

### 2. Run Pipeline Scripts Directly

You can run the pipeline scripts for local processing:

```bash
python engine/workflows/doc_to_chunks.py
```

- Modify the script or pass arguments for different files and processing modes.

### 3. Use Utility Scripts

Batch processing and maintenance scripts are available in `scripts/`:

```bash
python scripts/dir_pdf_to_md.py
python scripts/pinecone_clean.py
```

Refer to each script for specific usage.

---

## License

Copyright 2025
All rights reserved.
No part of this repository may be copied, modified, or used without explicit permission.
