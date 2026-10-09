import os
import uuid
import shutil
from fastapi import UploadFile, HTTPException
from pathlib import Path

# Base upload directory relative to project root
BASE_DIR = Path(__file__).resolve().parent.parent.parent
UPLOAD_ROOT = BASE_DIR / "uploads"

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".svg"}
ALLOWED_DOCUMENT_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png", ".doc", ".docx"}

CATEGORY_FOLDERS = {
    "identity": UPLOAD_ROOT / "identity",
    "property_documents": UPLOAD_ROOT / "property_documents",
    "guide_documents": UPLOAD_ROOT / "guide_documents",
    "property_images": UPLOAD_ROOT / "property_images",
    "guide_images": UPLOAD_ROOT / "guide_images",
    "event_images": UPLOAD_ROOT / "event_images",
}

for folder in CATEGORY_FOLDERS.values():
    folder.mkdir(parents=True, exist_ok=True)

def save_uploaded_file_sync(file: UploadFile, category: str = "identity") -> str:
    """
    Saves an uploaded file to the specified category subfolder and returns the relative URL.
    """
    if category not in CATEGORY_FOLDERS:
        category = "identity"

    dest_dir = CATEGORY_FOLDERS[category]
    filename = file.filename or "upload.bin"
    ext = Path(filename).suffix.lower()

    if category in ("property_images", "guide_images", "event_images"):
        if ext not in ALLOWED_IMAGE_EXTENSIONS:
            raise HTTPException(status_code=400, detail=f"Invalid image type {ext}. Allowed: {ALLOWED_IMAGE_EXTENSIONS}")
    else:
        if ext not in ALLOWED_DOCUMENT_EXTENSIONS:
            raise HTTPException(status_code=400, detail=f"Invalid document type {ext}. Allowed: {ALLOWED_DOCUMENT_EXTENSIONS}")

    # Generate unique filename to avoid collision
    unique_filename = f"{uuid.uuid4().hex[:12]}_{Path(filename).name}"
    file_path = dest_dir / unique_filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return f"/uploads/{category}/{unique_filename}"

async def save_uploaded_file(file: UploadFile, category: str = "identity") -> str:
    return save_uploaded_file_sync(file, category)
