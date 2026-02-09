import base64
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from openai import OpenAI

load_dotenv()


def clean_whitespace(text: str) -> str:
    """
    Collapse multiple whitespace characters into single spaces.

    Useful for cleaning noisy extracted Markdown before sending to models.
    """
    return re.sub(r"\s+", " ", text).strip()


# Shared enhancement instruction for both Gemini and OpenAI models.
# Goal: repair structure without inventing content.
prompt = (
    "You are a Markdown/HTML expert. The following Markdown was extracted from a document "
    "and may contain formatting issues such as broken headings, corrupted tables, misplaced "
    "paragraphs, or incorrect ordering.\n\n"
    "Please fix the Markdown so that:\n"
    "- Headings use correct hierarchy (#, ##, ###). Break long headings into multi-level where appropriate.\n"
    "- Tables are valid Markdown tables using pipes (|) with proper headers and separators.\n"
    "- Text that belongs in tables is moved into the correct table cells.\n"
    "- Section order remains logical and consistent with the source.\n"
    "- Do NOT add new content and do NOT delete existing content — only reorganize and reformat.\n"
    "- If footnotes exist, preserve their numbering and place them near the references.\n\n"
    "Return ONLY the corrected Markdown (no explanations, comments, or extra text).\n\n"
    "Original Markdown:\n\n"
)


def gemini_enhancer(
    markdown_text: str,
    model_name: str = "gemini-2.5-flash-lite",
) -> str:
    """
    Enhance extracted Markdown using Gemini.

    The model:
      - repairs heading hierarchy
      - reconstructs Markdown tables
      - rearranges misplaced content
      - preserves original meaning and text

    Args:
        markdown_text (str): Raw Markdown extracted from the document.
        model_name (str): Gemini model identifier.

    Returns:
        str: Corrected Markdown (no explanations).
    """

    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    response = client.models.generate_content(
        model=model_name,
        contents=prompt + markdown_text,
    )

    return response.text.strip()


def openai_enhancer(
    markdown_text: str,
    model_name: str = "gpt-4.1-mini",
) -> dict:
    """
    Enhance extracted Markdown using OpenAI.

    The model:
      - fixes heading structure
      - repairs and formats tables
      - keeps document order logical
      - does not hallucinate or drop content

    Args:
        markdown_text (str): Raw extracted Markdown.
        model_name (str): OpenAI model name.

    Returns:
        dict:
          {
            "content": str,   # corrected Markdown
            "tokens": int     # token usage for monitoring cost
          }
    """

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    response = client.chat.completions.create(
        model=model_name,
        messages=[{"role": "user", "content": prompt + markdown_text}],
        temperature=0,
    )

    return {
        "content": response.choices[0].message.content.strip(),
        "tokens": response.usage.total_tokens if response.usage else float("nan"),
    }
