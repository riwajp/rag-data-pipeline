import json

from bs4 import BeautifulSoup
from markdownify import markdownify as md


def parse_heading_sections(html_path):
    with open(html_path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    page = soup
    if not page:
        raise ValueError("No <div class='page'> found")

    sections = []
    current_stack = []

    # Iterate over all children
    for node in page.children:
        if not getattr(node, "name", None):
            continue  # skip text nodes

        # Check if node is a heading
        if node.name in ["h1", "h2", "h3", "h4", "h5", "h6"]:
            level = int(node.name[1])
            heading_text = node.get_text(strip=True)

            # Pop headings from stack that are >= current level
            while current_stack and current_stack[-1]["level"] >= level:
                finished = current_stack.pop()
                # If content empty, add heading itself
                if not finished["content"]:
                    finished["content"].append(finished["heading"])
                if current_stack:
                    current_stack[-1]["content"].append(finished)
                else:
                    sections.append(finished)

            # Start new heading section
            current_stack.append(
                {"heading": heading_text, "level": level, "content": []}
            )
        else:
            # Regular content → add to the deepest heading
            if current_stack:
                current_stack[-1]["content"].append(md(str(node)).strip())

    # Close remaining stack
    while current_stack:
        finished = current_stack.pop()
        # If content empty, add heading itself
        if not finished["content"]:
            finished["content"].append(finished["heading"])
        if current_stack:
            current_stack[-1]["content"].append(finished)
        else:
            sections.append(finished)

    return sections


# Example usage
if __name__ == "__main__":
    html_file = "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/WP26-PhaseII-Guidance_enhanced.html"
    output_json = "./sections.json"

    sections = parse_heading_sections(html_file)

    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(sections, f, ensure_ascii=False, indent=2)

    print(f"Saved {len(sections)} sections to {output_json}")
