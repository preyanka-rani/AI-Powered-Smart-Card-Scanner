"""
Test Script - Verify all services are working
Run this to test OCR, AI, and Database connectivity
"""

import sys
import os


def test_ocr():
    """Test OCR Service"""
    print("\n1️⃣ Testing OCR Service...")
    try:
        from app.services.ocr_service import OCRService

        ocr = OCRService()
        print("   ✅ OCR Service initialized")
        return True
    except Exception as e:
        print(f"   ❌ OCR Service failed: {str(e)}")
        return False


def test_ai():
    """Test AI Service"""
    print("\n2️⃣ Testing AI Service...")
    try:
        from app.services.ai_service import AIService

        ai = AIService()
        print("   ✅ AI Service initialized")

        # Test classification
        test_text = (
            "John Doe\nSoftware Engineer\nTech Corp\n+1234567890\njohn@example.com"
        )
        card_type = ai.classify_card_type(test_text)
        print(f"   ✅ Classification test: {card_type}")

        return True
    except Exception as e:
        print(f"   ❌ AI Service failed: {str(e)}")
        return False


def test_database():
    """Test Database Connection"""
    print("\n3️⃣ Testing Database Connection...")
    try:
        from app.models.database import engine

        conn = engine.connect()
        conn.close()
        print("   ✅ Database connection successful")
        return True
    except Exception as e:
        print(f"   ❌ Database connection failed: {str(e)}")
        return False


def test_vcf():
    """Test VCF Generator"""
    print("\n4️⃣ Testing VCF Generator...")
    try:
        from app.utils.vcf_generator import VCFGenerator

        vcf_gen = VCFGenerator()
        print("   ✅ VCF Generator initialized")
        return True
    except Exception as e:
        print(f"   ❌ VCF Generator failed: {str(e)}")
        return False


if __name__ == "__main__":
    print("=" * 50)
    print("🧪 AI Card Scanner - Service Tests")
    print("=" * 50)

    results = []

    results.append(("OCR", test_ocr()))
    results.append(("AI", test_ai()))
    results.append(("Database", test_database()))
    results.append(("VCF", test_vcf()))

    print("\n" + "=" * 50)
    print("📊 Test Results:")
    print("=" * 50)

    for service, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{service:15} {status}")

    all_passed = all(result[1] for result in results)

    if all_passed:
        print("\n🎉 All tests passed! System is ready.")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        sys.exit(1)
