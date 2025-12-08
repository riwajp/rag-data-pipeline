from pathlib import Path

from markdown import markdown

from utils.llm_enhancer import gemini_api_call


def enhance_markdown(input_path: Path | str, output_dir: Path | str):
    """
    Reads a markdown file, sends to Gemini, writes corrected markdown + html output.
    """
    input_path = Path(input_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Read original markdown
    with open(input_path, "r", encoding="utf-8") as f:
        original_md = f.read()

    # Enhance with Gemini
    enhanced_md = gemini_api_call(original_md)

    # Output file paths
    output_md_path = output_dir / f"{input_path.stem}_enhanced.md"
    output_html_path = output_dir / f"{input_path.stem}_enhanced.html"

    # Write enhanced markdown
    with open(output_md_path, "w", encoding="utf-8") as f:
        f.write(enhanced_md)

    # Convert to HTML
    html_content = markdown(enhanced_md, extensions=["tables"])

    # Write HTML
    with open(output_html_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    print("✓ Enhanced MD:", output_md_path)
    print("✓ Generated HTML:", output_html_path)


# Example usage
if __name__ == "__main__":
    input_md = "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/data/extracted-files/markdown/WP26-PhaseII-Guidance.md"
    output_dir = "./"

    enhance_markdown(input_md, output_dir)
