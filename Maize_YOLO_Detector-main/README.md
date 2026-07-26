# Maize Leaf Disease Detection System

A full-stack application for detecting diseases in maize leaves using AI-powered image analysis with YOLOv8.

## 🌟 Features

- **AI-Powered Detection**: Uses YOLOv8 model for accurate disease identification
- **Real-time Analysis**: Instant disease detection with confidence scores
- **Severity Assessment**: Classifies disease severity (mild, moderate, severe)
- **Treatment Recommendations**: Provides actionable treatment advice
- **Detection History**: Track all previous analyses
- **Modern UI**: Clean, responsive interface with dark/light themes

## 🏗️ Architecture

```
┌─────────────────┐         ┌─────────────────┐         ┌─────────────────┐
│   React         │         │   FastAPI       │         │   PostgreSQL    │
│   Frontend      │◄────────┤   Backend       │◄────────┤   Database      │
│   (Port 5173)   │  HTTP   │   (Port 8000)   │  SQL    │   (Port 2005)   │
└─────────────────┘         └─────────────────┘         └─────────────────┘
```

## 📁 Project Structure

```
maize_leaf_detection/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── main.py         # FastAPI application
│   │   ├── config.py       # Configuration settings
│   │   ├── models.py       # Database models
│   │   ├── schemas.py      # Pydantic schemas
│   │   ├── crud.py         # Database operations
│   │   ├── database.py     # Database connection
│   │   ├── routes/         # API endpoints
│   │   │   ├── detection.py
│   │   │   └── history.py
│   │   ├── services/       # Business logic
│   │   │   ├── yolo_service.py
│   │   │   └── severity_service.py
│   │   └── utils/          # Utility functions
│   │       └── image_utils.py
│   ├── model/              # YOLOv8 model files
│   │   └── best.pt
│   ├── uploads/            # Uploaded images
│   ├── results/            # Processed results
│   ├── .env                # Environment variables
│   ├── requirements.txt    # Python dependencies
│   └── init_db.py          # Database initialization
│
├── frontend/               # React frontend
│   ├── src/
│   │   ├── App.jsx         # Main app component
│   │   ├── Navbar.jsx      # Navigation bar
│   │   ├── pages/          # Page components
│   │   │   ├── Home.jsx
│   │   │   ├── Upload.jsx
│   │   │   └── Results.jsx
│   │   ├── components/     # Reusable components
│   │   │   ├── Footer.jsx
│   │   │   └── LoadingSpinner.jsx
│   │   ├── services/       # API service layer
│   │   │   └── api.js      # Backend API calls
│   │   ├── context/        # React context
│   │   │   └── ThemeContext.jsx
│   │   └── data/           # Mock data (for development)
│   │       └── mockData.js
│   ├── .env                # Environment variables
│   ├── package.json        # Node dependencies
│   └── vite.config.js      # Vite configuration
│
├── test_integration.py     # Integration test script
├── start_servers.ps1       # PowerShell server launcher
├── INTEGRATION_STATUS.md   # Integration tracking
└── README.md              # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- PostgreSQL 14+
- Git

### 1. Clone Repository

```bash
git clone <repository-url>
cd maize_leaf_detection
```

### 2. Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
# Edit .env file with your database credentials:
# DB_USER=postgres
# DB_PASSWORD=your_password
# DB_HOST=localhost
# DB_PORT=5432
# DB_NAME=maize_detection

# Initialize database
python init_db.py

# Start backend server
python -m uvicorn app.main:app --reload --port 8000
```

Backend will be available at:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs

### 3. Frontend Setup

```bash
# Open new terminal
cd frontend

# Install dependencies
npm install

# Configure environment
# Create .env file with:
# VITE_API_BASE_URL=http://localhost:8000

# Start development server
npm run dev
```

Frontend will be available at: http://localhost:5173

### 4. Quick Test (Optional)

```bash
# From project root
python test_integration.py
```

## 🎯 Quick Start (Automated)

### Windows PowerShell

```powershell
.\start_servers.ps1
```

This will:
1. Start both backend and frontend servers
2. Open them in separate terminal windows
3. Run integration tests
4. Display server URLs

## 📖 Usage

1. **Open Application**
   - Navigate to http://localhost:5173 in your browser

2. **Upload Image**
   - Go to Upload page
   - Drag and drop or click to select a maize leaf image
   - Supported formats: JPG, PNG, JPEG
   - Max size: 10MB

3. **View Results**
   - Wait for AI analysis (usually 2-5 seconds)
   - View detected disease, confidence score, severity
   - See treatment recommendations
   - Download annotated image

4. **Browse History**
   - *(Coming soon)* View past detections

## 🔧 Configuration

### Backend (.env)

```env
# Database
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=2005
DB_NAME=maize_detection

# Model
MODEL_PATH=../model/best.pt
YOLO_CONFIDENCE_THRESHOLD=0.25
YOLO_IOU_THRESHOLD=0.45

# Upload
MAX_UPLOAD_SIZE=10485760  # 10MB
```

### Frontend (.env)

```env
VITE_API_BASE_URL=http://localhost:8000
```

## 🧪 Testing

### Integration Tests

```bash
python test_integration.py
```

Tests:
- Backend health check
- Frontend server status
- CORS configuration
- API endpoint accessibility

### Manual Testing

1. **Health Check**
   ```bash
   curl http://localhost:8000/health
   ```

2. **Upload Image**
   ```bash
   curl -X POST http://localhost:8000/api/detect/upload \
     -F "file=@test_image.jpg"
   ```

3. **Get History**
   ```bash
   curl http://localhost:8000/api/history
   ```

## 📚 API Documentation

### Endpoints

#### POST `/api/detect/upload`
Upload image for disease detection

**Request:**
- Content-Type: multipart/form-data
- Body: file (image/jpeg, image/png)

**Response:**
```json
{
  "id": 1,
  "original_filename": "leaf.jpg",
  "upload_timestamp": "2025-02-22T10:30:00",
  "detections": [
    {
      "disease_name": "Northern Leaf Blight",
      "confidence": 0.8548,
      "affected_area_percentage": 8.93,
      "severity": "moderate",
      "bbox": [100, 150, 300, 400]
    }
  ]
}
```

#### GET `/api/history`
Get detection history

**Query Parameters:**
- skip (int): Offset for pagination (default: 0)
- limit (int): Number of records (default: 50)

**Response:**
```json
[
  {
    "id": 1,
    "original_filename": "leaf.jpg",
    "upload_timestamp": "2025-02-22T10:30:00",
    "detections": [...]
  }
]
```

#### GET `/api/history/{id}`
Get specific detection by ID

#### GET `/api/detect/{id}/result-image`
Get annotated result image

#### GET `/api/detect/{id}/original-image`
Get original uploaded image

Full API documentation: http://localhost:8000/docs

## 🎨 Frontend Pages

### Home Page
- Welcome message
- System overview
- Quick start button

### Upload Page
- Drag & drop interface
- File validation
- Tips for best results
- Real-time upload progress

### Results Page
- Annotated image display
- Disease information
- Confidence score
- Severity level
- Affected area percentage
- Treatment recommendations
- Lifestyle tips

## 🔒 Security Notes

**Development Mode:**
- CORS allows all origins (`*`)
- Debug mode enabled
- Detailed error messages

**Production Recommendations:**
1. Update CORS to specific domain
2. Enable HTTPS
3. Add authentication
4. Implement rate limiting
5. Sanitize file uploads
6. Use environment secrets properly
7. Enable database SSL

## 🐛 Troubleshooting

### Backend won't start

```bash
# Check Python version
python --version  # Should be 3.9+

# Check if port 8000 is in use
netstat -ano | findstr :8000

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Frontend won't start

```bash
# Check Node version
node --version  # Should be 18+

# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install

# Check if port 5173 is in use
netstat -ano | findstr :5173
```

### Database connection error

1. Check PostgreSQL is running
2. Verify credentials in backend/.env
3. Ensure database exists:
   ```sql
   CREATE DATABASE maize_detection;
   ```
4. Run: `python init_db.py`

### CORS errors

1. Verify backend CORS settings in `backend/app/main.py`
2. Check frontend API URL in `frontend/.env`
3. Ensure both servers are running

### Model not found

1. Check model path in `backend/app/config.py`
2. Verify `model/best.pt` exists
3. Download YOLOv8 model if missing

## 📦 Dependencies

### Backend
- FastAPI 0.104.1
- Uvicorn 0.24.0
- SQLAlchemy 2.0.23
- Psycopg2 2.9.9
- Ultralytics (YOLOv8)
- Pillow 10.1.0
- Python-multipart

### Frontend
- React 19.2.0
- React Router DOM 7.1.4
- Vite 7.3.1
- Lucide React (icons)

## 🛣️ Roadmap

### Phase 1 (Current)
- ✅ Basic disease detection
- ✅ Image upload interface
- ✅ Results display
- ✅ Frontend-backend integration

### Phase 2
- [ ] Detection history page
- [ ] User authentication
- [ ] Batch upload support
- [ ] Statistics dashboard

### Phase 3
- [ ] Mobile app
- [ ] Offline detection
- [ ] Cloud deployment
- [ ] Multi-language support

### Phase 4
- [ ] Real-time detection (webcam)
- [ ] Treatment tracking
- [ ] Weather integration
- [ ] Farmer network/community

## 📄 License

[Add your license here]

## 👥 Contributors

[Add contributors here]

## 📞 Support

For issues or questions:
1. Check [INTEGRATION_STATUS.md](./INTEGRATION_STATUS.md)
2. Review API docs: http://localhost:8000/docs
3. Open an issue on GitHub
4. Contact: [your-email]

---

**Built with ❤️ for farmers and agricultural professionals**
