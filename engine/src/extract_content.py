import base64
import os
from pathlib import Path
from typing import List

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption
from openai import OpenAI

SUPPORTED_EXTS = {".pdf", ".docx", ".doc", ".pptx", ".ppt", ".png"}

CONFIG = {}


def docling_extractor(file_path: Path, use_ocr: bool = False) -> dict | None:
    """
    Convert a supported document into structured, page-level text data.

    Extracts Markdown for each page and attaches Docling confidence scores.
    Also detects whether a page contains image placeholders.

    Returns a dictionary of the form:

    {
        "pages": [
            {
                "page_number": int,
                "content": str,           # Markdown for this page
                "confidence": {
                    "parse_score": float,
                    "layout_score": float,
                    "ocr_score": float | None,
                    "mean_score": float,
                    "low_score": float
                },
                "has_image": bool         # True if Docling detected image markers
            },
            ...
        ],
        "lowest_score": float,            # lowest confidence across document
        "avg_score": float                # document-wide mean confidence
    }

    Returns:
        dict | None: Parsed document structure, or None if extraction fails.
    """

    pdf_pipeline_options = PdfPipelineOptions(
        do_ocr=use_ocr,  # OCR disabled — use native text when available
    )

    converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(pipeline_options=pdf_pipeline_options)
        }
    )

    # Validate file type
    if file_path.suffix.lower() not in SUPPORTED_EXTS:
        print(f"Unsupported file type: {file_path}")
        return None

    try:
        result = converter.convert(str(file_path))
        doc = result.document
        page_confidences = result.confidence.pages

        # Export combined Markdown with page delimiter
        full_markdown = doc.export_to_markdown(
            mark_meta=True,
            page_break_placeholder="<--- page --->",
        )

        # Split Markdown back into logical pages
        pages_content = full_markdown.split("<--- page --->")

        pages = []

        for i, content in enumerate(pages_content):
            confidence_scores = page_confidences.get(i)

            if confidence_scores:
                confidence_dict = {
                    "parse_score": confidence_scores.parse_score,
                    "layout_score": confidence_scores.layout_score,
                    "ocr_score": confidence_scores.ocr_score,
                    "mean_score": confidence_scores.mean_score,
                    "low_score": confidence_scores.low_score,
                }
            else:
                confidence_dict = {}

            pages.append(
                {
                    "page_number": i,
                    "content": content.strip(),
                    "confidence": confidence_dict,
                    # Docling embeds <!-- image --> markers for detected images
                    "has_image": "<!-- image -->" in content,
                }
            )

        return {
            "pages": pages,
            "lowest_score": result.confidence.low_score,
            "avg_score": result.confidence.mean_score,
        }

    except Exception as e:
        print(f"Failed extraction: {file_path} : {e}")
        import traceback

        traceback.print_exc()
        return None


def openai_images_to_markdown(
    image_paths: List[str],
    model_name: str = "gpt-4.1-mini",
) -> dict:
    """
    Convert one or more page images to clean Markdown using OpenAI VLM.

    The model should:

    - preserve headings, paragraphs, lists, and structure
    - reconstruct tables faithfully
    - describe visual diagrams (arrows, flows, highlights, etc.)
    - avoid hallucinating or removing content

    Args:
        image_paths (List[str]):
            Paths to local image files representing the document page(s).

        model_name (str):
            Response model to use (default: gpt-4.1-mini).

    Returns:
        dict: {
            "content": str,      # Generated Markdown
            "tokens": int        # Total token usage
        }
    """

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    content = []

    # System-style instruction to control behavior
    instructions = (
        "You are a Markdown/HTML extraction expert.\n"
        "You are given one or more images of document pages.\n"
        "Your task is to produce clean, faithful Markdown that preserves structure:\n"
        "- Headings (#, ##, ###)\n"
        "- Tables\n"
        "- Paragraphs and bullet lists\n"
        "- Footnotes\n"
        "- Diagram meaning (explain arrows, flows, labels — without inventing content)\n\n"
        "Do NOT remove content.\n"
        "Do NOT add anything that is not present in the images.\n"
    )

    content.append({"type": "input_text", "text": instructions})

    # Attach encoded images
    for img_path in image_paths:
        img_bytes = Path(img_path).read_bytes()
        img_b64 = base64.b64encode(img_bytes).decode("utf-8")

        content.append(
            {
                "type": "input_image",
                "image_url": f"data:image/png;base64,{img_b64}",
            }
        )

    # Call Responses API
    response = client.responses.create(
        model=model_name,
        input=[{"role": "user", "content": content}],
    )

    return {
        "content": response.output_text.strip(),
        "tokens": response.usage.total_tokens if response.usage else float("nan"),
    }
