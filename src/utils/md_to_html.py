import markdown


def md_to_html_processor(md_text):
    html = markdown.markdown(md_text, extensions=["tables"])

    return html


# process_dir_recursive(
#     "/home/riwaj/Desktop/Work/FOA Project/data-pipeline-old/final-processed-files",
#     "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/data/enhanced-files",
#     md_to_html_processor,
# )
