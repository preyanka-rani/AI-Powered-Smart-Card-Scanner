"""
OCR Service using EasyOCR
Singleton pattern for efficient model loading
Supports multi-language text extraction
"""

import easyocr
import os
from typing import List
import numpy as np
from PIL import Image
import cv2


class OCRService:
    """
    OCR Service Class (Singleton)
    Handles text extraction from images using EasyOCR
    """

    _instance = None
    _reader = None

    def __new__(cls):
        """
        Singleton pattern implementation
        Ensures only one OCR reader instance is created
        """
        if cls._instance is None:
            cls._instance = super(OCRService, cls).__new__(cls)
            cls._instance._initialize_reader()
        return cls._instance

    def _initialize_reader(self):
        """
        Initialize EasyOCR reader with supported languages
        Loads model once and reuses it
        """
        if self._reader is None:
            try:
                # Get languages from environment or use default
                languages = os.getenv("OCR_LANGUAGES", "en,bn").split(",")
                languages = [lang.strip() for lang in languages]

                print(f"🔄 Initializing EasyOCR with languages: {languages}")

                # Initialize EasyOCR reader
                self._reader = easyocr.Reader(
                    languages, gpu=True if self._check_gpu() else False, verbose=False
                )

                print("✅ EasyOCR initialized successfully")

            except Exception as e:
                print(f"❌ Error initializing EasyOCR: {str(e)}")
                raise

    def _check_gpu(self) -> bool:
        """
        Check if GPU is available for processing
        """
        try:
            import torch

            return torch.cuda.is_available()
        except:
            return False

    def _preprocess_image(self, image_path: str) -> str:
        """
        Preprocess image for better OCR results
        - Resize if too large
        - Convert to grayscale
        - Apply thresholding
        - Denoise
        """
        try:
            # Read image
            img = cv2.imread(image_path)

            # Resize if too large (max 2000px width)
            height, width = img.shape[:2]
            if width > 2000:
                scale = 2000 / width
                img = cv2.resize(img, None, fx=scale, fy=scale)

            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

            # Apply adaptive thresholding
            thresh = cv2.adaptiveThreshold(
                gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
            )

            # Denoise
            denoised = cv2.fastNlMeansDenoising(thresh, None, 10, 7, 21)

            # Save preprocessed image temporarily
            preprocessed_path = image_path.replace(".jpg", "_processed.jpg")
            cv2.imwrite(preprocessed_path, denoised)

            return preprocessed_path

        except Exception as e:
            print(f"⚠️ Preprocessing failed: {str(e)}, using original image")
            return image_path

    def extract_text(self, image_path: str, preprocess: bool = True) -> str:
        """
        Extract text from image using EasyOCR

        Args:
            image_path: Path to the image file
            preprocess: Whether to preprocess image before OCR

        Returns:
            Extracted text as string
        """
        try:
            # Preprocess image if enabled
            if preprocess:
                processed_path = self._preprocess_image(image_path)
            else:
                processed_path = image_path

            # Perform OCR
            results = self._reader.readtext(
                processed_path,
                detail=0,  # Return only text, no bounding boxes
                paragraph=False,  # Return line by line
            )

            # Clean up preprocessed image
            if preprocess and processed_path != image_path:
                try:
                    os.remove(processed_path)
                except:
                    pass

            # Combine all text lines
            extracted_text = "\n".join(results)

            # Clean text
            extracted_text = self._clean_text(extracted_text)

            return extracted_text

        except Exception as e:
            print(f"❌ OCR extraction error: {str(e)}")
            raise Exception(f"Failed to extract text from image: {str(e)}")

    def _clean_text(self, text: str) -> str:
        """
        Clean extracted text
        - Remove extra whitespace
        - Remove special characters
        - Normalize line breaks
        """
        # Remove extra whitespace
        text = " ".join(text.split())

        # Normalize line breaks
        text = text.replace("\n\n", "\n")

        # Remove leading/trailing whitespace
        text = text.strip()

        return text

    def extract_text_with_positions(self, image_path: str) -> List[dict]:
        """
        Extract text with bounding box positions
        Useful for advanced processing

        Returns:
            List of dicts with 'text', 'bbox', 'confidence'
        """
        try:
            results = self._reader.readtext(image_path, detail=1)

            formatted_results = []
            for bbox, text, confidence in results:
                formatted_results.append(
                    {"text": text, "bbox": bbox, "confidence": float(confidence)}
                )

            return formatted_results

        except Exception as e:
            print(f"❌ OCR extraction error: {str(e)}")
            raise Exception(f"Failed to extract text with positions: {str(e)}")


# Singleton instance
ocr_service = OCRService()
