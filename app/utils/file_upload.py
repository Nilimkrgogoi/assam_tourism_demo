import uuid
from fastapi import UploadFile, HTTPException
from pathlib import Path

# Base upload directory relative to project root
BASE_DIR = Path(__file__).resolve().parent.parent.parent
UPLOAD_ROOT = BASE_DIR / "uploads"

# SVG intentionally excluded from user uploads to prevent Stored XSS
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_DOCUMENT_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}

MAX_IMAGE_BYTES = 5 * 1024 * 1024      # 5 MB
MAX_DOCUMENT_BYTES = 10 * 1024 * 1024  # 10 MB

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

def _validate_magic_bytes(header: bytes, ext: str) -> bool:
    if ext in (".jpg", ".jpeg"):
        return header.startswith(b"\xff\xd8\xff")
    if ext == ".png":
        return header.startswith(b"\x89PNG\r\n\x1a\n")
    if ext == ".webp":
        return len(header) >= 12 and header[:4] == b"RIFF" and header[8:12] == b"WEBP"
    if ext == ".pdf":
        return header.startswith(b"%PDF-")
    return False

def save_uploaded_file_sync(file: UploadFile, category: str = "identity") -> str:
    """
    Validates extension, file size, and magic bytes, then saves an uploaded file
    to the specified category subfolder and returns the relative URL.
    """
    if category not in CATEGORY_FOLDERS:
        raise HTTPException(status_code=400, detail="Invalid upload category.")

    dest_dir = CATEGORY_FOLDERS[category]
    filename = file.filename or "upload.bin"
    ext = Path(filename).suffix.lower()

    is_image_cat = category in ("property_images", "guide_images", "event_images")
    if is_image_cat:
        if ext not in ALLOWED_IMAGE_EXTENSIONS:
            raise HTTPException(status_code=400, detail=f"Invalid image type {ext}. Allowed: {sorted(ALLOWED_IMAGE_EXTENSIONS)}")
        max_bytes = MAX_IMAGE_BYTES
    else:
        if ext not in ALLOWED_DOCUMENT_EXTENSIONS:
            raise HTTPException(status_code=400, detail=f"Invalid document type {ext}. Allowed: {sorted(ALLOWED_DOCUMENT_EXTENSIONS)}")
        max_bytes = MAX_DOCUMENT_BYTES

    content = file.file.read(max_bytes + 1)
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(content) > max_bytes:
        raise HTTPException(status_code=413, detail=f"File exceeds maximum allowed size ({max_bytes // (1024 * 1024)} MB).")

    if not _validate_magic_bytes(content[:16], ext):
        raise HTTPException(status_code=400, detail="File content does not match the declared file extension.")

    unique_filename = f"{uuid.uuid4().hex[:16]}{ext}"
    file_path = dest_dir / unique_filename

    with open(file_path, "wb") as buffer:
        buffer.write(content)

    return f"/uploads/{category}/{unique_filename}"

async def save_uploaded_file(file: UploadFile, category: str = "identity") -> str:
    return save_uploaded_file_sync(file, category)
