from pathlib import Path

from pdf2image import convert_from_path


def pdf_to_images(
    pdf_path: Path,
    first_page: int,  # 1-based
    last_page: int,  # 1-based
    output_dir: str = "images",
    dpi: int = 100,
    quality: int = 75,
) -> list[str]:
    """
    Convert PDF pages to JPEG images and save them.

    Args:
        pdf_path: Path to input PDF.
        first_page: First page number (1-based).
        last_page:Last page number (1-based).
        output_dir: Directory to save images.
        dpi: Resolution in dots per inch.
        quality: JPEG quality (1-100).


    Returns:
        List of paths to saved images.
    """
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    pages = convert_from_path(
        pdf_path,
        dpi=dpi,
        grayscale=False,
        fmt="jpeg",
        size=800,
        first_page=first_page,
        last_page=last_page,
    )

    image_paths = []
    # Compute starting index for naming
    start_idx = first_page if first_page is not None else 1

    for i, page in enumerate(pages, start=start_idx):
        img_path = out_dir / f"page_{i}.jpg"
        page.save(img_path, format="JPEG", quality=quality)
        image_paths.append(str(img_path))

    return image_paths


# # Example usage: convert first 3 pages
# images = pdf_to_images(
#     "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/data/raw-files/Innovations.pdf",
#     dpi=100,
#     quality=75,
#     first_page=1,
#     last_page=3,
# )
# print(images)

# # Example usage: convert all pages
# all_images = pdf_to_images(
#     "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/data/raw-files/Innovations.pdf",
#     dpi=100,
#     quality=75,
# )
# print(all_images)
