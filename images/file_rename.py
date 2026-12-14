
import argparse
import os

parser = argparse.ArgumentParser(description="Rename files in a folder sequentially.")
parser.add_argument("folder_path", help="Path to the folder containing the files")
folder_path = parser.parse_args().folder_path

# Get all files in the folder
files = [
    f for f in os.listdir(folder_path)
    if os.path.isfile(os.path.join(folder_path, f))
]

# Sort files by creation time (oldest first)
files.sort(
    key=lambda f: os.path.getctime(
        os.path.join(folder_path, f)
    )
)

# Rename files sequentially
for index, filename in enumerate(files, start=1):

    # Preserve original file extension
    extension = os.path.splitext(filename)[1]

    old_path = os.path.join(folder_path, filename)
    new_path = os.path.join(folder_path, f"{index}{extension}")

    os.rename(old_path, new_path)

    print(f"{filename}  -->  {index}{extension}")

print("Renaming completed!")
