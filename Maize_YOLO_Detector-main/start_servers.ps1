# Start Both Servers Script
# This script starts both the frontend and backend servers

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Starting Maize Leaf Detection System" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Get the script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# Check if backend directory exists
$backendDir = Join-Path $scriptDir "backend"
if (-not (Test-Path $backendDir)) {
    Write-Host "❌ Backend directory not found!" -ForegroundColor Red
    Write-Host "   Expected: $backendDir" -ForegroundColor Yellow
    exit 1
}

# Check if frontend directory exists
$frontendDir = Join-Path $scriptDir "frontend"
if (-not (Test-Path $frontendDir)) {
    Write-Host "❌ Frontend directory not found!" -ForegroundColor Red
    Write-Host "   Expected: $frontendDir" -ForegroundColor Yellow
    exit 1
}

Write-Host "📁 Project Directory: $scriptDir" -ForegroundColor Green
Write-Host ""

# Start Backend
Write-Host "🚀 Starting Backend Server..." -ForegroundColor Yellow
Write-Host "   URL: http://localhost:8000" -ForegroundColor Gray
Write-Host "   API Docs: http://localhost:8000/docs" -ForegroundColor Gray
Write-Host ""

$backendJob = Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$backendDir'; Write-Host '=== BACKEND SERVER ===' -ForegroundColor Green; python -m uvicorn app.main:app --reload --port 8000"
) -PassThru

Start-Sleep -Seconds 2

# Start Frontend
Write-Host "🎨 Starting Frontend Server..." -ForegroundColor Yellow
Write-Host "   URL: http://localhost:5173" -ForegroundColor Gray
Write-Host ""

$frontendJob = Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$frontendDir'; Write-Host '=== FRONTEND SERVER ===' -ForegroundColor Cyan; npm run dev"
) -PassThru

Start-Sleep -Seconds 3

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  ✅ Both Servers Started!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "📊 Server Information:" -ForegroundColor Cyan
Write-Host "  • Frontend:  http://localhost:5173" -ForegroundColor White
Write-Host "  • Backend:   http://localhost:8000" -ForegroundColor White
Write-Host "  • API Docs:  http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "🔧 Process IDs:" -ForegroundColor Cyan
Write-Host "  • Backend PID:  $($backendJob.Id)" -ForegroundColor White
Write-Host "  • Frontend PID: $($frontendJob.Id)" -ForegroundColor White
Write-Host ""
Write-Host "📝 Next Steps:" -ForegroundColor Yellow
Write-Host "  1. Wait for both servers to start (check the new windows)" -ForegroundColor Gray
Write-Host "  2. Open browser to http://localhost:5173" -ForegroundColor Gray
Write-Host "  3. Navigate to Upload page" -ForegroundColor Gray
Write-Host "  4. Upload a maize leaf image" -ForegroundColor Gray
Write-Host "  5. View detection results" -ForegroundColor Gray
Write-Host ""
Write-Host "⚠️  To stop servers: Close both PowerShell windows" -ForegroundColor Yellow
Write-Host "    Or use Ctrl+C in each window" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press any key to run integration tests..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

Write-Host ""
Write-Host "🧪 Running Integration Tests..." -ForegroundColor Cyan
Write-Host ""

# Run integration test
cd $scriptDir
python test_integration.py

Write-Host ""
Write-Host "✅ Setup complete! Open http://localhost:5173 in your browser" -ForegroundColor Green
Write-Host ""
