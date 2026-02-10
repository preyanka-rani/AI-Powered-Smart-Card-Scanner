# Ai-Powered Smart Card Scanner



## Getting started

To make it easy for you to get started with GitLab, here's a list of recommended next steps.

Already a pro? Just edit this # AI-Powered Smart Card Scanner

A production-ready web application that uses AI and OCR to scan and extract information from visiting cards, ID cards, and NID cards. Built with Next.js, FastAPI, EasyOCR, and Groq AI.

## 🌟 Features

- **📸 Camera Capture**: Use device camera to scan cards in real-time
- **🤖 AI-Powered OCR**: Extract text in English and Bangla using EasyOCR
- **🧠 Intelligent Classification**: Automatically detect card type (Visiting Card, ID Card, NID Card)
- **📊 Structured Data Extraction**: Convert unstructured text to JSON using Groq AI
- **📇 VCF Generation**: Create downloadable contact files with embedded images
- **📍 GPS Tracking**: Capture location data with each scan
- **💾 PostgreSQL Database**: Store all scan records with full metadata
- **🎨 Modern UI**: Clean, responsive interface built with Next.js and Tailwind CSS

## 🏗️ Architecture

```
ai-powered-smart-card-scanner/
├── frontend/                    # Next.js Frontend
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx      # Root layout
│   │   │   ├── page.tsx        # Home page
│   │   │   └── globals.css     # Global styles
│   │   └── components/
│   │       └── CardScanner.tsx # Main scanner component
│   ├── package.json
│   ├── tsconfig.json
│   └── tailwind.config.js
│
└── backend/                     # FastAPI Backend
    ├── app/
    │   ├── api/
    │   │   └── endpoints.py    # API routes
    │   ├── services/
    │   │   ├── ocr_service.py  # EasyOCR integration
    │   │   └── ai_service.py   # Groq AI integration
    │   ├── models/
    │   │   ├── database.py     # SQLAlchemy setup
    │   │   └── card_scan.py    # Database model
    │   └── utils/
    │       └── vcf_generator.py # VCF file generation
    ├── uploads/                 # Stored files
    │   ├── cards/              # Card images
    │   └── vcf/                # Generated VCF files
    ├── main.py                 # FastAPI entry point
    ├── requirements.txt        # Python dependencies
    └── .env.example           # Environment variables template
```

## 🚀 Installation & Setup

### Prerequisites

- **Node.js** 18+ and npm
- **Python** 3.9+
- **PostgreSQL** 14+
- **Groq API Key** (Get from [console.groq.com](https://console.groq.com))

### Backend Setup

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create and activate virtual environment**:
   ```bash
   python -m venv venv
   
   # On Linux/Mac:
   source venv/bin/activate
   
   # On Windows:
   venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up PostgreSQL database**:
   ```bash
   # Create database
   sudo -u postgres psql
   CREATE DATABASE card_scanner_db;
   CREATE USER your_user WITH PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE card_scanner_db TO your_user;
   \q
   ```

5. **Configure environment variables**:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your credentials:
   ```env
   DATABASE_URL=postgresql://your_user:your_password@localhost:5432/card_scanner_db
   GROQ_API_KEY=your_groq_api_key_here
   HOST=0.0.0.0
   PORT=8000
   CORS_ORIGINS=http://localhost:3000
   OCR_LANGUAGES=en,bn
   ```

6. **Run the backend server**:
   ```bash
   python main.py
   ```
   
   Backend will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Configure environment**:
   ```bash
   # .env.local is already created with:
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```

4. **Run the development server**:
   ```bash
   npm run dev
   ```
   
   Frontend will be available at `http://localhost:3000`

## 📖 Usage

1. **Open the application** in your browser: `http://localhost:3000`

2. **Click "Start Camera"** to activate your device camera

3. **Position the card** in the camera view and click "📸 Capture Image"

4. **Click "✨ Scan Card"** to process the image

5. **View extracted information** displayed on screen

6. **Download VCF file** by clicking "📥 Download VCF Contact File"

## 🔌 API Endpoints

### POST `/api/scan-card`
Scan a card and extract information

**Request**:
- `file`: Image file (multipart/form-data)
- `latitude`: GPS latitude (optional)
- `longitude`: GPS longitude (optional)

**Response**:
```json
{
  "card_type": "Visiting Card",
  "extracted_data": {
    "name": "John Doe",
    "designation": "Software Engineer",
    "company": "Tech Corp",
    "phone": "+1234567890",
    "email": "john@example.com",
    "address": "123 Main St"
  },
  "vcf_download_url": "/uploads/vcf/contact_uuid.vcf",
  "scan_time": "2026-02-08T12:00:00",
  "location": {
    "latitude": 23.8103,
    "longitude": 90.4125
  }
}
```

### GET `/api/scans`
Get all scans with pagination

**Query Parameters**:
- `skip`: Number of records to skip (default: 0)
- `limit`: Max records to return (default: 10)

### GET `/api/scans/{scan_id}`
Get a specific scan by ID

### GET `/health`
Health check endpoint

## 🧪 Testing

### Test OCR Service
```bash
cd backend
python -c "from app.services.ocr_service import OCRService; ocr = OCRService(); print('✅ OCR Ready')"
```

### Test AI Service
```bash
cd backend
python -c "from app.services.ai_service import AIService; ai = AIService(); print('✅ AI Ready')"
```

### Test Database Connection
```bash
cd backend
python -c "from app.models.database import engine; engine.connect(); print('✅ Database Connected')"
```

## 🛠️ Technology Stack

### Frontend
- **Next.js 14** - React framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **Axios** - HTTP client

### Backend
- **FastAPI** - High-performance web framework
- **EasyOCR** - Optical character recognition
- **Groq API** - AI-powered text analysis (LLaMA 3.3)
- **SQLAlchemy** - ORM for PostgreSQL
- **OpenCV** - Image preprocessing
- **Pillow** - Image manipulation

### Database
- **PostgreSQL** - Relational database

## 📦 Deployment

### Backend Deployment (Docker)

Create `Dockerfile` in backend:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t card-scanner-backend .
docker run -p 8000:8000 --env-file .env card-scanner-backend
```

### Frontend Deployment (Vercel)

```bash
cd frontend
npm run build
vercel deploy
```

## 🔐 Security Notes

- Never commit `.env` files to version control
- Use environment variables for all sensitive data
- Implement rate limiting for production
- Add authentication for API endpoints
- Sanitize file uploads
- Use HTTPS in production

## 🐛 Troubleshooting

### OCR not working
- Ensure image is clear and well-lit
- Check if EasyOCR models are downloaded
- Try preprocessing the image

### AI extraction failing
- Verify Groq API key is valid
- Check API rate limits
- Ensure OCR text has sufficient content

### Database connection errors
- Verify PostgreSQL is running
- Check DATABASE_URL format
- Ensure database user has proper permissions

### Camera not accessible
- Grant camera permissions in browser
- Use HTTPS (required for camera access)
- Check browser compatibility

## 📝 License

MIT License - See LICENSE file for details

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a pull request

## 👨‍💻 Author

Built with ❤️ by AI Engineering Team

## 📞 Support

For issues and questions:
- GitHub Issues: [Create an issue]
- Email: support@example.com

---

**Note**: This is a production-ready minimal working example. For enterprise deployment, consider adding:
- User authentication (JWT, OAuth)
- Rate limiting
- Monitoring and logging (Sentry, LogRocket)
- Caching (Redis)
- Load balancing
- CI/CD pipelines
- Automated testing and make it your own. Want to make it easy? [Use the template at the bottom](#editing-this-readme)!

## Add your files

- [ ] [Create](https://docs.gitlab.com/ee/user/project/repository/web_editor.html#create-a-file) or [upload](https://docs.gitlab.com/ee/user/project/repository/web_editor.html#upload-a-file) files
- [ ] [Add files using the command line](https://docs.gitlab.com/topics/git/add_files/#add-files-to-a-git-repository) or push an existing Git repository with the following command:

```
cd existing_repo
git remote add origin https://codelab.ba-systems.com/ml/ai-powered-smart-card-scanner.git
git branch -M main
git push -uf origin main
```

## Integrate with your tools

- [ ] [Set up project integrations](https://codelab.ba-systems.com/ml/ai-powered-smart-card-scanner/-/settings/integrations)

## Collaborate with your team

- [ ] [Invite team members and collaborators](https://docs.gitlab.com/ee/user/project/members/)
- [ ] [Create a new merge request](https://docs.gitlab.com/ee/user/project/merge_requests/creating_merge_requests.html)
- [ ] [Automatically close issues from merge requests](https://docs.gitlab.com/ee/user/project/issues/managing_issues.html#closing-issues-automatically)
- [ ] [Enable merge request approvals](https://docs.gitlab.com/ee/user/project/merge_requests/approvals/)
- [ ] [Set auto-merge](https://docs.gitlab.com/user/project/merge_requests/auto_merge/)

## Test and Deploy

Use the built-in continuous integration in GitLab.

- [ ] [Get started with GitLab CI/CD](https://docs.gitlab.com/ee/ci/quick_start/)
- [ ] [Analyze your code for known vulnerabilities with Static Application Security Testing (SAST)](https://docs.gitlab.com/ee/user/application_security/sast/)
- [ ] [Deploy to Kubernetes, Amazon EC2, or Amazon ECS using Auto Deploy](https://docs.gitlab.com/ee/topics/autodevops/requirements.html)
- [ ] [Use pull-based deployments for improved Kubernetes management](https://docs.gitlab.com/ee/user/clusters/agent/)
- [ ] [Set up protected environments](https://docs.gitlab.com/ee/ci/environments/protected_environments.html)

***

# Editing this README

When you're ready to make this README your own, just edit this file and use the handy template below (or feel free to structure it however you want - this is just a starting point!). Thanks to [makeareadme.com](https://www.makeareadme.com/) for this template.

## Suggestions for a good README

Every project is different, so consider which of these sections apply to yours. The sections used in the template are suggestions for most open source projects. Also keep in mind that while a README can be too long and detailed, too long is better than too short. If you think your README is too long, consider utilizing another form of documentation rather than cutting out information.

## Name
Choose a self-explaining name for your project.

## Description
Let people know what your project can do specifically. Provide context and add a link to any reference visitors might be unfamiliar with. A list of Features or a Background subsection can also be added here. If there are alternatives to your project, this is a good place to list differentiating factors.

## Badges
On some READMEs, you may see small images that convey metadata, such as whether or not all the tests are passing for the project. You can use Shields to add some to your README. Many services also have instructions for adding a badge.

## Visuals
Depending on what you are making, it can be a good idea to include screenshots or even a video (you'll frequently see GIFs rather than actual videos). Tools like ttygif can help, but check out Asciinema for a more sophisticated method.

## Installation
Within a particular ecosystem, there may be a common way of installing things, such as using Yarn, NuGet, or Homebrew. However, consider the possibility that whoever is reading your README is a novice and would like more guidance. Listing specific steps helps remove ambiguity and gets people to using your project as quickly as possible. If it only runs in a specific context like a particular programming language version or operating system or has dependencies that have to be installed manually, also add a Requirements subsection.

## Usage
Use examples liberally, and show the expected output if you can. It's helpful to have inline the smallest example of usage that you can demonstrate, while providing links to more sophisticated examples if they are too long to reasonably include in the README.

## Support
Tell people where they can go to for help. It can be any combination of an issue tracker, a chat room, an email address, etc.

## Roadmap
If you have ideas for releases in the future, it is a good idea to list them in the README.

## Contributing
State if you are open to contributions and what your requirements are for accepting them.

For people who want to make changes to your project, it's helpful to have some documentation on how to get started. Perhaps there is a script that they should run or some environment variables that they need to set. Make these steps explicit. These instructions could also be useful to your future self.

You can also document commands to lint the code or run tests. These steps help to ensure high code quality and reduce the likelihood that the changes inadvertently break something. Having instructions for running tests is especially helpful if it requires external setup, such as starting a Selenium server for testing in a browser.

## Authors and acknowledgment
Show your appreciation to those who have contributed to the project.

## License
For open source projects, say how it is licensed.

## Project status
If you have run out of energy or time for your project, put a note at the top of the README saying that development has slowed down or stopped completely. Someone may choose to fork your project or volunteer to step in as a maintainer or owner, allowing your project to keep going. You can also make an explicit request for maintainers.
