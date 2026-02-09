from bs4 import BeautifulSoup
from markdownify import markdownify as md

from engine.src.utils.md_to_html import md_to_html_processor


def md_to_section_tree(markdown: str):
    """
    Parse markdown as html and build a hierarchical section tree based on headings (h1–h6).

    Returns a list like:

    [
        {
            "heading": "Title",
            "level": 1,
            "content": [
                "paragraph text",
                {
                    "heading": "Subheading",
                    "level": 2,
                    "content": [...]
                }
            ]
        }
    ]
    """

    html = md_to_html_processor(markdown)
    page = BeautifulSoup(html, "html.parser")

    sections = []
    stack = []

    for node in page.children:
        if not getattr(node, "name", None):
            continue

        # Heading nodes
        if node.name.startswith("h") and node.name[1:].isdigit():
            level = int(node.name[1])
            heading_text = node.get_text(strip=True)

            # pop until parent level is found
            while stack and stack[-1]["level"] >= level:
                finished = stack.pop()
                if not finished["content"]:
                    finished["content"].append(finished["heading"])

                if stack:
                    stack[-1]["content"].append(finished)
                else:
                    sections.append(finished)

            stack.append({"heading": heading_text, "level": level, "content": []})

        # Non-heading content
        else:
            if stack:
                stack[-1]["content"].append(md(str(node)).strip())

    # flush remaining stack
    while stack:
        finished = stack.pop()
        if not finished["content"]:
            finished["content"].append(finished["heading"])

        if stack:
            stack[-1]["content"].append(finished)
        else:
            sections.append(finished)

    return sections
