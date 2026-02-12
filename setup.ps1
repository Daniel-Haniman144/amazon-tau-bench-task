# Setup script for amazon-tau-bench-tasks (Windows PowerShell)
# This script installs dependencies and sets up pre-commit hooks

$ErrorActionPreference = "Stop"

Write-Host "🚀 Setting up amazon-tau-bench-tasks..." -ForegroundColor Green

# Check if we're in a git repository
if (-not (Test-Path .git)) {
    Write-Host "❌ Error: Not in a git repository. Please run this script from the project root." -ForegroundColor Red
    exit 1
}

# Install Python dependencies
Write-Host "📦 Installing Python dependencies..." -ForegroundColor Cyan
pip install -r requirements.txt

# Install pre-commit hooks
Write-Host "🔧 Installing pre-commit hooks..." -ForegroundColor Cyan
pre-commit install

# Verify pre-commit installation
try {
    $version = pre-commit --version
    Write-Host "✅ Pre-commit hooks installed successfully!" -ForegroundColor Green
    Write-Host "   Hooks will now run automatically on every commit." -ForegroundColor Green
} catch {
    Write-Host "❌ Error: Pre-commit installation failed." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "✅ Setup complete! You're ready to start working." -ForegroundColor Green
Write-Host ""
Write-Host "Note: Pre-commit hooks are now active and will:" -ForegroundColor Yellow
Write-Host "  • Run code quality checks on tool files"
Write-Host "  • Run tool functionality tests"
Write-Host "  • Check for trailing whitespace and other common issues"
Write-Host ""
Write-Host "To manually run pre-commit on all files: pre-commit run --all-files"
