import inspect
import os


def process_dir_recursive(input_dir, output_dir, processor, *, overwrite=False):
    """
    Walks input_dir recursively.
    Calls processor on each file.

    Processor can have one of these signatures:
        processor(input_path)
        processor(input_path, input_root)

    Must return:
        (output_filename: str, output_content: str)
        OR None to skip

    Output directory mirrors input directory structure.
    """
    sig = inspect.signature(processor)
    n_args = len(sig.parameters)

    for root, dirs, files in os.walk(input_dir):
        for file in files:
            input_path = os.path.join(root, file)

            # Mirror folder structure
            relative = os.path.relpath(root, input_dir)
            output_subdir = os.path.join(output_dir, relative)
            os.makedirs(output_subdir, exist_ok=True)

            # Predict output filename (assumes _enhanced.md convention)
            base, _ = os.path.splitext(file)
            output_filename = f"{base}_enhanced.md"
            output_path = os.path.join(output_subdir, output_filename)

            # Skip if already processed
            if not overwrite and os.path.exists(output_path):
                print(f"⏭ Skipping (already exists): {input_path}")
                continue

            print(f"Processing {input_path}")

            # Call processor
            if n_args == 1:
                result = processor(input_path)
            elif n_args == 2:
                result = processor(input_path, input_dir)
            else:
                raise ValueError("Processor must accept 1 or 2 arguments")

            if result is None:
                continue

            output_filename, output_content = result
            output_path = os.path.join(output_subdir, output_filename)

            with open(output_path, "w", encoding="utf-8") as f:
                f.write(output_content)

            print(f"✔ Saved: {output_path}")
