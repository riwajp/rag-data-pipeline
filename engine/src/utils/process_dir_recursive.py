import os


def process_dir_recursive(
    input_dir,
    processor,
):
    """
    Walks input_dir recursively.
    Calls processor on each file.

    Processor can have one of these signatures:
        processor(input_path)
    """

    for root, dirs, files in os.walk(input_dir):
        for file in files:
            input_path = os.path.join(root, file)

            print(f"Processing {input_path}")

            # Call processor
            processor(input_path)

            print(f"✔ Processing completed!")
