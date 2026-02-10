"""
VCF (vCard) Generator
Generates VCF 3.0 format contact files
Includes photo embedding support
"""

import os
import base64
from typing import Dict, Any
from datetime import datetime
import uuid


class VCFGenerator:
    """
    VCF Generator Class
    Generates vCard 3.0 format contact files
    """

    def __init__(self):
        """
        Initialize VCF Generator
        """
        self.vcf_dir = "uploads/vcf"

        # Ensure VCF directory exists
        os.makedirs(self.vcf_dir, exist_ok=True)

    def generate_vcf(
        self, extracted_data: Dict[str, Any], card_type: str, image_path: str
    ) -> str:
        """
        Generate VCF file from extracted data

        Args:
            extracted_data: Dictionary with extracted information
            card_type: Type of card (Visiting Card, ID Card, NID Card)
            image_path: Path to card image (will be embedded in VCF)

        Returns:
            Filename of generated VCF file
        """
        try:
            # Generate unique filename
            vcf_filename = f"contact_{uuid.uuid4()}.vcf"
            vcf_path = os.path.join(self.vcf_dir, vcf_filename)

            # Build vCard content
            vcf_content = self._build_vcard(extracted_data, card_type, image_path)

            # Write to file
            with open(vcf_path, "w", encoding="utf-8") as f:
                f.write(vcf_content)

            print(f"✅ VCF file generated: {vcf_filename}")

            return vcf_filename

        except Exception as e:
            print(f"❌ VCF generation error: {str(e)}")
            raise Exception(f"Failed to generate VCF file: {str(e)}")

    def _build_vcard(
        self, data: Dict[str, Any], card_type: str, image_path: str
    ) -> str:
        """
        Build vCard 3.0 format content

        VCF Format:
        BEGIN:VCARD
        VERSION:3.0
        FN:Full Name
        N:Last;First;Middle;;
        TEL;TYPE=WORK,VOICE:+1234567890
        EMAIL;TYPE=WORK:email@example.com
        ORG:Company Name
        TITLE:Job Title
        ADR;TYPE=WORK:;;Street;City;State;ZIP;Country
        PHOTO;ENCODING=BASE64;TYPE=JPEG:[base64 image data]
        END:VCARD
        """
        vcf_lines = []

        # Start vCard
        vcf_lines.append("BEGIN:VCARD")
        vcf_lines.append("VERSION:3.0")

        # Full Name (FN) - Required field
        name = data.get("name") or "Unknown Contact"
        vcf_lines.append(f"FN:{self._escape_vcf(name)}")

        # Structured Name (N)
        # Format: Last;First;Middle;Prefix;Suffix
        name_parts = name.split()
        if len(name_parts) >= 2:
            last_name = name_parts[-1]
            first_name = " ".join(name_parts[:-1])
            vcf_lines.append(
                f"N:{self._escape_vcf(last_name)};{self._escape_vcf(first_name)};;;"
            )
        else:
            vcf_lines.append(f"N:{self._escape_vcf(name)};;;;")

        # Phone Number
        phone = data.get("phone")
        if phone:
            # Clean phone number
            phone = str(phone).replace(" ", "").replace("-", "")
            vcf_lines.append(f"TEL;TYPE=WORK,VOICE:{phone}")

        # Email
        email = data.get("email")
        if email:
            vcf_lines.append(f"EMAIL;TYPE=WORK:{self._escape_vcf(email)}")

        # Organization and Title (for Visiting Card and ID Card)
        if card_type in ["Visiting Card", "ID Card"]:
            company = data.get("company") or data.get("organization")
            if company:
                vcf_lines.append(f"ORG:{self._escape_vcf(company)}")

            designation = data.get("designation")
            if designation:
                vcf_lines.append(f"TITLE:{self._escape_vcf(designation)}")

        # Address
        address = data.get("address")
        if address:
            # VCF Address format: ;;Street;City;State;ZIP;Country
            vcf_lines.append(f"ADR;TYPE=WORK:;;{self._escape_vcf(address)};;;;")

        # Website (for Visiting Card)
        website = data.get("website")
        if website:
            vcf_lines.append(f"URL;TYPE=WORK:{website}")

        # Notes (additional info)
        notes = []

        # Add card type
        notes.append(f"Card Type: {card_type}")

        # Add extra fields based on card type
        if card_type == "NID Card":
            nid_number = data.get("nid_number")
            if nid_number:
                notes.append(f"NID Number: {nid_number}")

            dob = data.get("dob")
            if dob:
                notes.append(f"Date of Birth: {dob}")

            blood_group = data.get("blood_group")
            if blood_group:
                notes.append(f"Blood Group: {blood_group}")

        elif card_type == "ID Card":
            id_number = data.get("id_number")
            if id_number:
                notes.append(f"ID Number: {id_number}")

            expiry_date = data.get("expiry_date")
            if expiry_date:
                notes.append(f"Expiry Date: {expiry_date}")

        # Add timestamp
        notes.append(f"Scanned: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        if notes:
            note_text = "\\n".join(notes)
            vcf_lines.append(f"NOTE:{note_text}")

        # Embed Photo (Base64)
        if os.path.exists(image_path):
            try:
                photo_base64 = self._encode_image_base64(image_path)
                if photo_base64:
                    # VCF 3.0 format for embedded photo
                    vcf_lines.append("PHOTO;ENCODING=BASE64;TYPE=JPEG:")
                    # Split base64 into 76-character lines (VCF standard)
                    for i in range(0, len(photo_base64), 76):
                        vcf_lines.append(" " + photo_base64[i : i + 76])
            except Exception as e:
                print(f"⚠️ Could not embed photo: {str(e)}")

        # End vCard
        vcf_lines.append("END:VCARD")

        return "\n".join(vcf_lines)

    def _escape_vcf(self, text: str) -> str:
        """
        Escape special characters for VCF format
        """
        if not text:
            return ""

        # Convert to string if not already
        text = str(text)

        # Escape special characters
        text = text.replace("\\", "\\\\")  # Backslash
        text = text.replace(";", "\\;")  # Semicolon
        text = text.replace(",", "\\,")  # Comma
        text = text.replace("\n", "\\n")  # Newline

        return text

    def _encode_image_base64(self, image_path: str) -> str:
        """
        Encode image to base64 for embedding in VCF

        Args:
            image_path: Path to image file

        Returns:
            Base64 encoded image string
        """
        try:
            with open(image_path, "rb") as image_file:
                image_data = image_file.read()
                base64_data = base64.b64encode(image_data).decode("utf-8")
                return base64_data
        except Exception as e:
            print(f"❌ Image encoding error: {str(e)}")
            return ""

    def parse_vcf(self, vcf_path: str) -> Dict[str, Any]:
        """
        Parse VCF file back to dictionary (utility function)

        Args:
            vcf_path: Path to VCF file

        Returns:
            Dictionary with parsed data
        """
        try:
            with open(vcf_path, "r", encoding="utf-8") as f:
                vcf_content = f.read()

            data = {}

            for line in vcf_content.split("\n"):
                if ":" in line:
                    key, value = line.split(":", 1)

                    if key == "FN":
                        data["name"] = value
                    elif key.startswith("TEL"):
                        data["phone"] = value
                    elif key.startswith("EMAIL"):
                        data["email"] = value
                    elif key == "ORG":
                        data["organization"] = value
                    elif key == "TITLE":
                        data["title"] = value
                    elif key.startswith("ADR"):
                        data["address"] = value.replace(";;", "")

            return data

        except Exception as e:
            print(f"❌ VCF parsing error: {str(e)}")
            return {}


# Initialize generator
vcf_generator = VCFGenerator()
