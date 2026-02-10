"""
API Endpoints
Main router for all API endpoints
"""

from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
from typing import Optional
import os
import uuid
from datetime import datetime
import shutil

from app.services.ocr_service import OCRService
from app.services.ai_service import get_ai_service
from app.utils.vcf_generator import VCFGenerator
from app.models.database import SessionLocal
from app.models.card_scan import CardScan

router = APIRouter()

# Initialize services (singleton pattern)
ocr_service = OCRService()
vcf_generator = VCFGenerator()


@router.post("/scan-card")
async def scan_card(
    file: UploadFile = File(...),
    latitude: Optional[float] = Form(None),
    longitude: Optional[float] = Form(None),
):
    """
    Main endpoint to scan a card

    Process:
    1. Receive image file
    2. Extract text using OCR
    3. Classify card type using AI
    4. Extract structured data using AI
    5. Generate VCF file
    6. Save to database
    7. Return results
    """

    # Validate file type
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    # Generate unique filename
    file_extension = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    unique_filename = f"{uuid.uuid4()}.{file_extension}"
    card_image_path = os.path.join("uploads", "cards", unique_filename)

    try:
        # Save uploaded file
        with open(card_image_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Step 1: Extract text using OCR
        print("📝 Extracting text using OCR...")
        ocr_text = ocr_service.extract_text(card_image_path)

        if not ocr_text or len(ocr_text.strip()) < 5:
            raise HTTPException(
                status_code=400,
                detail="Could not extract text from image. Please ensure the card is clear and well-lit.",
            )

        print(f"✅ OCR extracted {len(ocr_text)} characters")

        # Get AI service instance
        ai_service = get_ai_service()

        card_type = ai_service.classify_card_type(ocr_text)
        print(f"✅ Card type: {card_type}")

        # Step 3: Extract structured data
        print("📊 Extracting structured data...")
        extracted_data = ai_service.extract_structured_data(ocr_text, card_type)
        print(f"✅ Extracted data: {extracted_data}")

        # Step 4: Generate VCF file
        print("📇 Generating VCF file...")
        vcf_filename = vcf_generator.generate_vcf(
            extracted_data, card_type, card_image_path
        )
        vcf_url = f"/uploads/vcf/{vcf_filename}"
        print(f"✅ VCF file: {vcf_url}")

        # Step 5: Try to save to database (optional)
        print("💾 Saving to database...")
        try:
            db = SessionLocal()
            try:
                card_scan = CardScan(
                    card_type=card_type,
                    extracted_data=extracted_data,
                    image_path=card_image_path,
                    scan_time=datetime.utcnow(),
                    latitude=latitude,
                    longitude=longitude,
                    vcf_path=vcf_url,
                )
                db.add(card_scan)
                db.commit()
                db.refresh(card_scan)
                print(f"✅ Saved to database with ID: {card_scan.id}")
            finally:
                db.close()
        except Exception as db_error:
            print(
                f"⚠️  Database save failed (continuing without persistence): {db_error}"
            )

        # Step 6: Return response
        return JSONResponse(
            status_code=200,
            content={
                "card_type": card_type,
                "extracted_data": extracted_data,
                "vcf_download_url": vcf_url,
                "scan_time": datetime.utcnow().isoformat(),
                "location": {"latitude": latitude, "longitude": longitude},
            },
        )

    except HTTPException as he:
        # Re-raise HTTP exceptions
        raise he
    except Exception as e:
        # Log and return error
        print(f"❌ Error processing card: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing card: {str(e)}")


@router.get("/scans")
async def get_all_scans(skip: int = 0, limit: int = 10):
    """
    Get all card scans from database
    """
    db = SessionLocal()
    try:
        scans = db.query(CardScan).offset(skip).limit(limit).all()
        return {
            "total": db.query(CardScan).count(),
            "scans": [
                {
                    "id": scan.id,
                    "card_type": scan.card_type,
                    "extracted_data": scan.extracted_data,
                    "scan_time": scan.scan_time.isoformat(),
                    "location": {
                        "latitude": scan.latitude,
                        "longitude": scan.longitude,
                    },
                }
                for scan in scans
            ],
        }
    finally:
        db.close()


@router.get("/scans/{scan_id}")
async def get_scan(scan_id: int):
    """
    Get a specific card scan by ID
    """
    db = SessionLocal()
    try:
        scan = db.query(CardScan).filter(CardScan.id == scan_id).first()
        if not scan:
            raise HTTPException(status_code=404, detail="Scan not found")

        return {
            "id": scan.id,
            "card_type": scan.card_type,
            "extracted_data": scan.extracted_data,
            "image_path": scan.image_path,
            "vcf_path": scan.vcf_path,
            "scan_time": scan.scan_time.isoformat(),
            "location": {"latitude": scan.latitude, "longitude": scan.longitude},
        }
    finally:
        db.close()
