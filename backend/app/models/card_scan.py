"""
Card Scan Model
Database model for storing card scan records
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, Text
from sqlalchemy.sql import func
from app.models.database import Base


class CardScan(Base):
    """
    CardScan Model
    Stores all information about a scanned card
    """

    __tablename__ = "card_scans"

    # Primary Key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # Card Information
    card_type = Column(String(50), nullable=False, index=True)
    # Options: "Visiting Card", "ID Card", "NID Card"

    # Extracted Data (JSON field for flexible schema)
    extracted_data = Column(JSON, nullable=False)
    # Example: {"name": "John Doe", "phone": "+123456", "email": "john@example.com"}

    # File Paths
    image_path = Column(String(500), nullable=False)
    # Path to stored card image

    vcf_path = Column(String(500), nullable=True)
    # Path to generated VCF file

    # Location Data
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    # Timestamps
    scan_time = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    # Automatically set to current time when record is created

    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Optional: OCR Raw Text (for debugging/analysis)
    ocr_raw_text = Column(Text, nullable=True)

    # Optional: Processing Status
    status = Column(String(20), default="completed", nullable=False)
    # Options: "processing", "completed", "failed"

    # Optional: Error Message (if processing failed)
    error_message = Column(Text, nullable=True)

    def __repr__(self):
        """
        String representation of CardScan object
        """
        return f"<CardScan(id={self.id}, type={self.card_type}, name={self.extracted_data.get('name', 'Unknown')})>"

    def to_dict(self):
        """
        Convert model to dictionary
        Useful for JSON serialization
        """
        return {
            "id": self.id,
            "card_type": self.card_type,
            "extracted_data": self.extracted_data,
            "image_path": self.image_path,
            "vcf_path": self.vcf_path,
            "location": {"latitude": self.latitude, "longitude": self.longitude},
            "scan_time": self.scan_time.isoformat() if self.scan_time else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "status": self.status,
            "error_message": self.error_message,
        }

    @classmethod
    def get_by_id(cls, db, scan_id: int):
        """
        Get scan by ID
        """
        return db.query(cls).filter(cls.id == scan_id).first()

    @classmethod
    def get_all(cls, db, skip: int = 0, limit: int = 10):
        """
        Get all scans with pagination
        """
        return db.query(cls).offset(skip).limit(limit).all()

    @classmethod
    def get_by_card_type(cls, db, card_type: str, skip: int = 0, limit: int = 10):
        """
        Get scans by card type
        """
        return (
            db.query(cls)
            .filter(cls.card_type == card_type)
            .offset(skip)
            .limit(limit)
            .all()
        )

    @classmethod
    def search_by_name(cls, db, name: str, skip: int = 0, limit: int = 10):
        """
        Search scans by name (case-insensitive)
        """
        return (
            db.query(cls)
            .filter(cls.extracted_data["name"].astext.ilike(f"%{name}%"))
            .offset(skip)
            .limit(limit)
            .all()
        )

    @classmethod
    def count_by_type(cls, db):
        """
        Count scans by card type
        """
        from sqlalchemy import func as sql_func

        result = (
            db.query(cls.card_type, sql_func.count(cls.id).label("count"))
            .group_by(cls.card_type)
            .all()
        )

        return {card_type: count for card_type, count in result}
