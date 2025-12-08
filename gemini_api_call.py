from google import genai

# Only run this block for Gemini Developer API
# Make sure you installed: pip install --upgrade google-generativeai


def gemini_api_call(markdown_text: str, model_name: str = "gemini-2.5-flash") -> str:
    """
    Send the given markdown_text to Gemini to fix document structure (headings, tables, ordering, etc.).
    Returns the corrected markdown as plain text.
    """
    prompt = (
        "You are a Markdown/HTML expert. The following Markdown was extracted from a document and may "
        "have formatting issues: incorrect headings, missing tables or broken tables, incorrect "
        "section order, paragraphs that belong to tables, etc.\n\n"
        "Please **fix the Markdown** so that: \n"
        "- Headings use correct `#`, `##`, etc. based on the document structure. Also separate heading into multilevel form where possible.\n"
        "- Tables are properly formatted in Markdown (pipes `|`, headers, separators).\n"
        "- Text that belongs in tables but isn't should be moved into table cells.\n"
        "- The logical sequence of sections & content is correct and preserved.\n"
        "- Do **not** add new content or remove existing content — only reorganize and reformat existing content.\n\n"
        "- If you find footnotes, dont change their order, put it just beside the places where it was referenced."
        "Return **only** the corrected Markdown, with no explanations or comments.\n\n"
        "Original Markdown:\n\n" + markdown_text
    )

    # AIzaSyDaa9hn3uJWNePit8KHD_q3Tw0eUZEEh_Y

    # AIzaSyDQBnlzWkL2zn4R3z70QaQO3ekV8Ei3AXA
    # AIzaSyC4CMVzgIa3k0XgNW79t6ppdsMbyUv76iA
    client = genai.Client(api_key="AIzaSyDaa9hn3uJWNePit8KHD_q3Tw0eUZEEh_Y")
    response = client.models.generate_content(model=model_name, contents=prompt)
    return response.text.strip()
