from collections import Counter

from bs4 import BeautifulSoup


def count_tags_from_file(html_path):
    # Read file
    with open(html_path, "r", encoding="utf-8") as f:
        html = f.read()

    # Parse DOM
    soup = BeautifulSoup(html, "html.parser")

    # Count tags
    tag_counts = Counter([tag.name for tag in soup.find_all()])

    return tag_counts


# Example usage
if __name__ == "__main__":
    html_file = "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/data/extracted-files/html/WP26-PhaseII-Guidance.html"  # change to your file
    counts = count_tags_from_file(html_file)

    for tag, count in counts.items():
        print(f"{tag}: {count}")
