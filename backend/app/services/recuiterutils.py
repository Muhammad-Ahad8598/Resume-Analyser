# 
# import shutil
# import os
# from zipfile import ZipFile

# def save_uploaded_file(file, folder="uploads"):
#     os.makedirs(folder, exist_ok=True)
#     file_path = os.path.join(folder, file.filename)
#     with open(file_path, "wb") as f:
#         shutil.copyfileobj(file.file, f)
#     return file_path

# def create_zip(files_paths, zip_name="shortlisted_resumes.zip"):
#     with ZipFile(zip_name, "w") as zipf:
#         for file in files_paths:
#             zipf.write(file, os.path.basename(file))
#     return zip_name

# recuiterutils.py

import shutil
import os
from zipfile import ZipFile

def save_uploaded_file(file, folder="tmp"):
    os.makedirs(folder, exist_ok=True)
    file_path = os.path.join(folder, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    return file_path

def create_zip(files_paths, zip_name="shortlisted_resumes.zip"):
    with ZipFile(zip_name, "w") as zipf:
        for file in files_paths:
            zipf.write(file, os.path.basename(file))
    return zip_name

def cleanup_files(files_paths):
    for file in files_paths:
        if os.path.exists(file):
            os.remove(file)
