"""
AI Service using Groq API
Handles card classification and structured data extraction
Uses GPT-4 for intelligent text analysis
"""

import os
from typing import Dict, Any
from dotenv import load_dotenv
from groq import Groq
import json

# Load environment variables
load_dotenv()


class AIService:
    """
    AI Service Class
    Handles card type classification and structured data extraction
    Uses Groq API (LLaMA models)
    """

    def __init__(self):
        """
        Initialize Groq client with API key from environment
        """
        self.api_key = os.getenv("GROQ_API_KEY")

        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")

        # Initialize Groq client
        self.client = Groq(api_key=self.api_key)

        # Model configuration
        self.model = "llama-3.3-70b-versatile"  # Fast and accurate

        print(f"✅ AI Service initialized with model: {self.model}")

    def classify_card_type(self, ocr_text: str) -> str:
        """
        Classify the type of card from OCR text

        Args:
            ocr_text: Raw text extracted from card

        Returns:
            Card type: "Visiting Card", "ID Card", or "NID Card"
        """
        try:
            prompt = f"""
You are an expert card classifier. Analyze the following text extracted from a card and classify it into one of these types:
1. "Visiting Card" - Business cards with company name, designation, contact info
2. "ID Card" - Student ID, Employee ID, or any organizational ID
3. "NID Card" - National ID card with government ID number

Text from card:
{ocr_text}

Respond with ONLY the card type, nothing else.
Examples: "Visiting Card" or "ID Card" or "NID Card"
"""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a card type classifier. Respond only with the card type.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.1,
                max_tokens=50,
            )

            card_type = response.choices[0].message.content.strip()

            # Validate card type
            valid_types = ["Visiting Card", "ID Card", "NID Card"]
            if card_type not in valid_types:
                # Try to match partial strings
                card_type_lower = card_type.lower()
                if "visiting" in card_type_lower or "business" in card_type_lower:
                    card_type = "Visiting Card"
                elif "nid" in card_type_lower or "national" in card_type_lower:
                    card_type = "NID Card"
                else:
                    card_type = "ID Card"

            return card_type

        except Exception as e:
            print(f"❌ Card classification error: {str(e)}")
            # Default to Visiting Card if classification fails
            return "Visiting Card"

    def extract_structured_data(self, ocr_text: str, card_type: str) -> Dict[str, Any]:
        """
        Extract structured data from OCR text based on card type

        Args:
            ocr_text: Raw text extracted from card
            card_type: Type of card (from classify_card_type)

        Returns:
            Dictionary with structured data
        """
        try:
            # Define schema based on card type
            if card_type == "Visiting Card":
                schema = {
                    "name": "Full name of the person",
                    "designation": "Job title or position",
                    "company": "Company or organization name",
                    "phone": "Phone number(s)",
                    "email": "Email address",
                    "address": "Physical address",
                    "website": "Website URL if available",
                }
            elif card_type == "NID Card":
                schema = {
                    "name": "Full name on NID",
                    "nid_number": "National ID number",
                    "dob": "Date of birth",
                    "address": "Address on NID",
                    "blood_group": "Blood group if available",
                }
            else:  # ID Card
                schema = {
                    "name": "Full name",
                    "id_number": "ID card number",
                    "designation": "Position or role",
                    "organization": "Organization name",
                    "expiry_date": "Expiry date if available",
                }

            # Create prompt for structured extraction
            schema_str = json.dumps(schema, indent=2)

            prompt = f"""
Extract information from this card text and return it as JSON.

Card Type: {card_type}

Expected JSON Schema:
{schema_str}

Text from card:
{ocr_text}

Rules:
1. Extract ONLY information that is clearly present in the text
2. Return null for fields that are not found
3. Do not hallucinate or guess information
4. Return valid JSON only
5. Use the exact field names from the schema

Respond with JSON only, no additional text.
"""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a data extraction expert. Extract structured information from text and return valid JSON only.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.1,
                max_tokens=500,
            )

            # Parse JSON response
            json_text = response.choices[0].message.content.strip()

            # Extract JSON from markdown code blocks if present
            if "```json" in json_text:
                json_text = json_text.split("```json")[1].split("```")[0].strip()
            elif "```" in json_text:
                json_text = json_text.split("```")[1].split("```")[0].strip()

            # Parse JSON
            extracted_data = json.loads(json_text)

            # Ensure all schema keys exist
            for key in schema.keys():
                if key not in extracted_data:
                    extracted_data[key] = None

            return extracted_data

        except json.JSONDecodeError as e:
            print(f"❌ JSON parsing error: {str(e)}")
            # Return default schema with null values
            return {key: None for key in schema.keys()}

        except Exception as e:
            print(f"❌ Data extraction error: {str(e)}")
            # Return default schema with null values
            default_schema = {
                "name": None,
                "phone": None,
                "email": None,
                "address": None,
            }
            return default_schema

    def enhance_extraction(
        self, ocr_text: str, initial_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Optional: Enhance extraction by filling missing fields
        Uses AI to infer or correct data

        Args:
            ocr_text: Original OCR text
            initial_data: Initially extracted data

        Returns:
            Enhanced data dictionary
        """
        try:
            # Count missing fields
            missing_fields = [k for k, v in initial_data.items() if v is None]

            if len(missing_fields) == 0:
                return initial_data

            prompt = f"""
Original OCR Text:
{ocr_text}

Currently extracted data:
{json.dumps(initial_data, indent=2)}

Missing fields: {', '.join(missing_fields)}

Try to find the missing information from the OCR text. Return the complete JSON with filled fields.
If a field is truly not present, keep it as null.

Return valid JSON only.
"""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You enhance data extraction. Return valid JSON only.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.1,
                max_tokens=500,
            )

            json_text = response.choices[0].message.content.strip()

            # Extract JSON
            if "```json" in json_text:
                json_text = json_text.split("```json")[1].split("```")[0].strip()
            elif "```" in json_text:
                json_text = json_text.split("```")[1].split("```")[0].strip()

            enhanced_data = json.loads(json_text)

            return enhanced_data

        except Exception as e:
            print(f"⚠️ Enhancement failed: {str(e)}, using initial data")
            return initial_data


# Don't initialize service at module level
# It will be initialized when first used in endpoints.py
ai_service = None


def get_ai_service():
    """Get or create AI service instance"""
    global ai_service
    if ai_service is None:
        ai_service = AIService()
    return ai_service
