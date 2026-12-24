"""Private local storage for document PDFs.

The configured root must be a persistent volume outside every public web root.
Stored objects are addressed only by server-generated opaque keys.
"""
import hashlib
import os
import re
import tempfile
import uuid
from pathlib import Path
from typing import BinaryIO

from fastapi import HTTPException, status

_KEY_PATTERN = re.compile(r"^[0-9a-f]{32}\\.pdf$")


def store_pdf(source: BinaryIO, root_value: str, max_bytes: int) -> tuple[str, int, str]:
    root = Path(root_value).expanduser().resolve()
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(root, 0o700)
    fd, temporary_name = tempfile.mkstemp(prefix=".upload-", suffix=".tmp", dir=root)
    digest = hashlib.sha256()
    total = 0
    header = b""
    try:
        with os.fdopen(fd, "wb") as target:
            while True:
                chunk = source.read(1024 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > max_bytes:
                    raise HTTPException(status_code=413, detail="File exceeds the upload limit")
                if len(header) < 8:
                    header += chunk[: 8 - len(header)]
                digest.update(chunk)
                target.write(chunk)
            target.flush()
            os.fsync(target.fileno())
        if total == 0 or not header.startswith(b"%PDF-"):
            raise HTTPException(status_code=415, detail="Only valid PDF files are accepted")
        key = f"{uuid.uuid4().hex}.pdf"
        destination = root / key
        os.replace(temporary_name, destination)
        os.chmod(destination, 0o600)
        return key, total, digest.hexdigest()
    except Exception:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise


def resolve_private_file(root_value: str, storage_key: str) -> Path:
    if not _KEY_PATTERN.fullmatch(storage_key):
        raise HTTPException(status_code=404, detail="Attachment not found")
    root = Path(root_value).expanduser().resolve()
    candidate = (root / storage_key).resolve()
    if candidate.parent != root or not candidate.is_file():
        raise HTTPException(status_code=404, detail="Attachment not found")
    return candidate
