# Project Structure Documentation

## Complete File Tree

```
ai-powered-smart-card-scanner/
│
├── README.md                           # Main documentation
├── start.sh                            # Quick start script (Linux/Mac)
├── start.bat                           # Quick start script (Windows)
│
├── frontend/                           # Next.js Frontend Application
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx             # Root layout component
│   │   │   ├── page.tsx               # Home page (main entry)
│   │   │   └── globals.css            # Global styles
│   │   └── components/
│   │       └── CardScanner.tsx        # Main scanner component
│   │
│   ├── public/                         # Static assets
│   ├── package.json                    # Node dependencies
│   ├── tsconfig.json                   # TypeScript config
│   ├── tailwind.config.js             # Tailwind CSS config
│   ├── postcss.config.js              # PostCSS config
│   ├── next.config.js                 # Next.js config
│   ├── .env.local                     # Environment variables
│   └── .gitignore                     # Git ignore rules
│
└── backend/                            # FastAPI Backend Application
    ├── app/
    │   ├── __init__.py
    │   │
    │   ├── api/
    │   │   ├── __init__.py
    │   │   └── endpoints.py           # API route handlers
    │   │
    │   ├── services/
    │   │   ├── __init__.py
    │   │   ├── ocr_service.py         # EasyOCR integration
    │   │   └── ai_service.py          # Groq AI integration
    │   │
    │   ├── models/
    │   │   ├── __init__.py
    │   │   ├── database.py            # SQLAlchemy setup
    │   │   └── card_scan.py           # CardScan model
    │   │
    │   └── utils/
    │       ├── __init__.py
    │       └── vcf_generator.py       # VCF file generator
    │
    ├── uploads/                        # File storage
    │   ├── cards/                     # Scanned card images
    │   │   └── .gitkeep
    │   └── vcf/                       # Generated VCF files
    │       └── .gitkeep
    │
    ├── main.py                        # FastAPI entry point
    ├── migrate.py                     # Database migration script
    ├── test_services.py              # Service testing script
    ├── requirements.txt              # Python dependencies
    ├── .env.example                  # Environment template
    └── .gitignore                    # Git ignore rules
```

## Module Descriptions

### Frontend Modules

#### `src/app/page.tsx`
- Main entry point for the application
- Renders the CardScanner component
- Provides layout and branding

#### `src/components/CardScanner.tsx`
- **Camera Control**: Start/stop camera stream
- **Image Capture**: Capture photo from video stream
- **GPS Location**: Capture user location
- **API Communication**: Send image to backend
- **Result Display**: Show extracted data
- **VCF Download**: Trigger contact file download

### Backend Modules

#### `main.py`
- FastAPI application initialization
- CORS middleware configuration
- Static file serving for uploads
- Health check endpoints
- Lifespan management (database setup)

#### `app/api/endpoints.py`
- **POST /api/scan-card**: Main scanning endpoint
- **GET /api/scans**: List all scans
- **GET /api/scans/{id}**: Get specific scan
- Orchestrates: OCR → AI → VCF → Database

#### `app/services/ocr_service.py`
**OCRService Class** (Singleton)
- Initialize EasyOCR reader (English + Bangla)
- Image preprocessing (resize, grayscale, threshold)
- Text extraction with confidence scores
- Multi-language support
- GPU acceleration when available

#### `app/services/ai_service.py`
**AIService Class**
- Initialize Groq API client
- **classify_card_type()**: Determine card type
- **extract_structured_data()**: Convert text to JSON
- **enhance_extraction()**: Fill missing fields
- Uses LLaMA 3.3 70B model

#### `app/models/database.py`
- SQLAlchemy engine configuration
- Session management
- Database initialization utilities
- Connection pooling

#### `app/models/card_scan.py`
**CardScan Model**
- Database table schema
- CRUD operations
- Query helpers (search, filter, count)
- JSON serialization

#### `app/utils/vcf_generator.py`
**VCFGenerator Class**
- Generate VCF 3.0 format files
- Embed base64 images
- Handle all card types
- Escape special characters
- Parse VCF files (utility)

## Data Flow

### Scanning Process

```
1. User Action
   ↓
2. Camera Capture (Frontend)
   ↓
3. Convert to Base64/Blob
   ↓
4. Send to API: POST /api/scan-card
   ↓
5. Save Image File (Backend)
   ↓
6. OCR Text Extraction
   ↓
7. AI Card Classification
   ↓
8. AI Data Extraction
   ↓
9. Generate VCF File
   ↓
10. Save to Database
   ↓
11. Return Response
   ↓
12. Display Results (Frontend)
   ↓
13. Download VCF
```

## Database Schema

### card_scans Table

| Column          | Type          | Description                    |
|-----------------|---------------|--------------------------------|
| id              | INTEGER       | Primary key (auto-increment)   |
| card_type       | VARCHAR(50)   | Visiting/ID/NID Card          |
| extracted_data  | JSON          | Structured information         |
| image_path      | VARCHAR(500)  | Path to card image            |
| vcf_path        | VARCHAR(500)  | Path to VCF file              |
| latitude        | FLOAT         | GPS latitude                  |
| longitude       | FLOAT         | GPS longitude                 |
| scan_time       | TIMESTAMP     | When card was scanned         |
| created_at      | TIMESTAMP     | Record creation time          |
| updated_at      | TIMESTAMP     | Last update time              |
| ocr_raw_text    | TEXT          | Raw OCR output (optional)     |
| status          | VARCHAR(20)   | processing/completed/failed   |
| error_message   | TEXT          | Error details if failed       |

## API Response Schemas

### Visiting Card
```json
{
  "name": "string",
  "designation": "string",
  "company": "string",
  "phone": "string",
  "email": "string",
  "address": "string",
  "website": "string"
}
```

### ID Card
```json
{
  "name": "string",
  "id_number": "string",
  "designation": "string",
  "organization": "string",
  "expiry_date": "string"
}
```

### NID Card
```json
{
  "name": "string",
  "nid_number": "string",
  "dob": "string",
  "address": "string",
  "blood_group": "string"
}
```

## Environment Variables

### Backend (.env)
```env
DATABASE_URL=postgresql://user:pass@localhost:5432/db
GROQ_API_KEY=your_api_key
HOST=0.0.0.0
PORT=8000
RELOAD=True
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=10485760
CORS_ORIGINS=http://localhost:3000
OCR_LANGUAGES=en,bn
```

### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Key Design Patterns

### 1. Singleton Pattern
- **OCRService**: Single EasyOCR instance (memory efficient)

### 2. Dependency Injection
- Database sessions injected via `get_db()`

### 3. Service Layer Architecture
- Separation of concerns: API ← Services ← Models

### 4. Repository Pattern
- CardScan model contains query methods

### 5. DTO (Data Transfer Objects)
- Pydantic models for request/response validation

## Error Handling

### Backend
- Try-catch blocks in all service methods
- HTTP exceptions with meaningful messages
- Logging for debugging

### Frontend
- Error state management
- User-friendly error messages
- Retry mechanisms

## Security Considerations

1. **Environment Variables**: All secrets in .env
2. **File Upload Validation**: Check file types
3. **Input Sanitization**: Clean user inputs
4. **CORS Configuration**: Whitelist origins
5. **Database Parameterization**: Prevent SQL injection
6. **API Rate Limiting**: (TODO for production)

## Performance Optimizations

1. **Singleton OCR**: Load model once
2. **Connection Pooling**: Database connections
3. **Image Preprocessing**: Optimize OCR accuracy
4. **Async Operations**: FastAPI async support
5. **Static File Serving**: Direct file access

## Testing Checklist

- [ ] Camera access works
- [ ] Image capture successful
- [ ] GPS location retrieved
- [ ] Backend receives file
- [ ] OCR extracts text
- [ ] AI classifies correctly
- [ ] Data extraction accurate
- [ ] VCF file generated
- [ ] Database saves record
- [ ] VCF downloads correctly

## Deployment Checklist

- [ ] Environment variables configured
- [ ] Database created and migrated
- [ ] Static files directory writable
- [ ] CORS origins updated
- [ ] HTTPS enabled
- [ ] API keys secured
- [ ] Rate limiting enabled
- [ ] Monitoring configured
- [ ] Backups scheduled
- [ ] Error logging active

## Future Enhancements

1. **Authentication**: JWT tokens, user accounts
2. **Batch Processing**: Multiple cards at once
3. **Export Options**: CSV, Excel, PDF
4. **Advanced Search**: Full-text search
5. **Analytics Dashboard**: Scan statistics
6. **Mobile Apps**: React Native version
7. **Offline Mode**: Local processing
8. **Custom Fields**: User-defined schemas
9. **Integration**: CRM, Email services
10. **Multi-tenancy**: Organization support
