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

## Directory Structure

- `src/` — Core pipeline scripts:
  - `extract_content.py` — Extracts content and metadata from supported files using Docling and OpenAI VLMs into markdown format.
  - `enhance_content.py` — Enhances markdown structure and formatting using LLMs.
  - `transform_content.py` — Converts markdown to a hierarchical section tree, crucial for semantic chunking.
  - `chunk-content.py` — Splits sectioned content into word-limited chunks.
  - `merge-chunks.py` — Merges consecutive chunks for optimal size and context.
  - `ingest-content.py` — Embeds chunks and upserts them into Pinecone.
  
- `src/utils/` — Utility modules:
  - `embedder.py` — Handles embedding generation via OpenAI.
  - `files.py` — File I/O helpers for text, Markdown, HTML, and JSON.
  - `md_to_html.py` — Converts Markdown to HTML.
  - `pdf_to_image.py` — Converts PDF pages to images for VLM processing.
  - `process_dir_recursive.py` — Recursively processes directories with custom processors.

---

## Dependencies

See `pyproject.toml` for required packages, including:
- `openai`, `google-genai`, `pinecone`, `docling`, `pdf2image`, `markdown`, `beautifulsoup4`, `markdownify`, and more.

---

## Environment Variables

- `OPENAI_API_KEY`,  `PINECONE_API_KEY` must be set in your environment or `.env` file.

---

## License
Copyright 2025
All rights reserved.
No part of this repository may be copied, modified, or used without explicit permission.
