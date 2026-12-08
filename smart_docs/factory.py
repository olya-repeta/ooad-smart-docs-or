"""Factory: choose the Document class by file extension. New formats are registered, not hard-coded."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from smart_docs.document import Document, ImageDocument, TextDocument
from smart_docs.ocr import OcrEngine, TesseractAdapter

Creator = Callable[[Path], Document]


class DocumentFactory:
    """.txt/.md -> TextDocument; .png/.jpg/.jpeg/.tif/.tiff -> ImageDocument with the factory's OCR
    (TesseractAdapter if none is given); anything else -> ValueError.
    """

    def __init__(self, ocr: OcrEngine | None = None):
        self._ocr: OcrEngine = ocr if ocr is not None else TesseractAdapter()
        self._registry: dict[str, Creator] = {}
        for ext in (".txt", ".md"):
            self.register(ext, TextDocument)
        for ext in (".png", ".jpg", ".jpeg", ".tif", ".tiff"):
            self.register(ext, self._create_image_document)

    def _create_image_document(self, path: Path) -> ImageDocument:
        return ImageDocument(path, self._ocr)

    def register(self, extension: str, creator: Creator) -> None:
        """Register a document creator for a file extension (case-insensitive)."""
        normalized = extension.lower()
        if not normalized.startswith("."):
            normalized = f".{normalized}"
        self._registry[normalized] = creator

    def create(self, path: str | Path) -> Document:
        """Create a Document instance matching the file's extension."""
        file_path = Path(path)
        creator = self._registry.get(file_path.suffix.lower())
        if creator is None:
            raise ValueError(f"Unsupported file extension: {file_path.suffix!r}")
        return creator(file_path)
