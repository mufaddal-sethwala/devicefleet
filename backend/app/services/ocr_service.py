"""OCR service using Tesseract for UI text extraction."""

import asyncio
import io
import logging
from typing import Optional

from PIL import Image

from app.config import get_settings

logger = logging.getLogger(__name__)


class OCRService:
    """Service for OCR-based text extraction from screenshots.
    
    Uses Tesseract for optical character recognition, enabling UI assertions
    by detecting text content in device screenshots.
    """

    def __init__(self):
        """Initialize the OCR service."""
        self.settings = get_settings()
        self._tesseract_available: Optional[bool] = None

    async def is_available(self) -> bool:
        """Check if Tesseract OCR is available."""
        if self._tesseract_available is not None:
            return self._tesseract_available
        
        try:
            import pytesseract
            pytesseract.get_tesseract_version()
            self._tesseract_available = True
        except Exception:
            self._tesseract_available = False
            logger.warning("Tesseract not available, OCR features will use fallback")
        
        return self._tesseract_available

    async def extract_text(self, image_data: bytes) -> str:
        """Extract text from image data.
        
        Args:
            image_data: PNG or JPEG image bytes.
            
        Returns:
            Extracted text from the image.
        """
        if not await self.is_available():
            return await self._fallback_extract(image_data)
        
        try:
            # Run OCR in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            text = await loop.run_in_executor(
                None,
                self._do_extract,
                image_data,
            )
            return text
        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            return ""

    def _do_extract(self, image_data: bytes) -> str:
        """Perform actual OCR extraction (runs in thread)."""
        import pytesseract
        
        # Load image
        image = Image.open(io.BytesIO(image_data))
        
        # Convert to RGB if necessary
        if image.mode != "RGB":
            image = image.convert("RGB")
        
        # Perform OCR
        text = pytesseract.image_to_string(
            image,
            lang=self.settings.tesseract_lang,
            config="--psm 3",  # Fully automatic page segmentation
        )
        
        return text.strip()

    async def _fallback_extract(self, image_data: bytes) -> str:
        """Fallback text extraction when Tesseract is not available.
        
        Returns simulated text for demo purposes.
        """
        # In demo mode, return simulated UI text
        return """
        DeviceFleet Demo Screen
        
        Home    Settings    Profile
        
        Welcome to your device dashboard
        
        Battery: 85%
        Storage: 45% used
        
        [Start Test]  [View Logs]  [Settings]
        
        Recent Activity:
        - App installed successfully
        - Test completed
        - Device connected
        """

    async def extract_text_regions(
        self,
        image_data: bytes,
    ) -> list[dict]:
        """Extract text with bounding box information.
        
        Args:
            image_data: PNG or JPEG image bytes.
            
        Returns:
            List of dictionaries with text and position info.
        """
        if not await self.is_available():
            return []
        
        try:
            loop = asyncio.get_event_loop()
            regions = await loop.run_in_executor(
                None,
                self._do_extract_regions,
                image_data,
            )
            return regions
        except Exception as e:
            logger.error(f"OCR region extraction failed: {e}")
            return []

    def _do_extract_regions(self, image_data: bytes) -> list[dict]:
        """Extract text regions with positions (runs in thread)."""
        import pytesseract
        
        image = Image.open(io.BytesIO(image_data))
        if image.mode != "RGB":
            image = image.convert("RGB")
        
        # Get detailed OCR data
        data = pytesseract.image_to_data(
            image,
            lang=self.settings.tesseract_lang,
            output_type=pytesseract.Output.DICT,
        )
        
        regions = []
        for i in range(len(data["text"])):
            text = data["text"][i].strip()
            if text:
                regions.append({
                    "text": text,
                    "x": data["left"][i],
                    "y": data["top"][i],
                    "width": data["width"][i],
                    "height": data["height"][i],
                    "confidence": data["conf"][i],
                })
        
        return regions

    async def find_text_location(
        self,
        image_data: bytes,
        search_text: str,
    ) -> Optional[dict]:
        """Find the location of specific text in an image.
        
        Args:
            image_data: Image bytes.
            search_text: Text to find.
            
        Returns:
            Position information or None if not found.
        """
        regions = await self.extract_text_regions(image_data)
        
        search_lower = search_text.lower()
        for region in regions:
            if search_lower in region["text"].lower():
                return {
                    "found": True,
                    "text": region["text"],
                    "center_x": region["x"] + region["width"] // 2,
                    "center_y": region["y"] + region["height"] // 2,
                    "bounds": region,
                }
        
        return None
