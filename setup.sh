#!/bin/bash

# Setup script for amazon-tau-bench-tasks
# This script installs dependencies and sets up pre-commit hooks

set -e  # Exit on error

echo "🚀 Setting up amazon-tau-bench-tasks..."

# Check if we're in a git repository
if [ ! -d .git ]; then
    echo "❌ Error: Not in a git repository. Please run this script from the project root."
    exit 1
fi

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Install pre-commit hooks
echo "🔧 Installing pre-commit hooks..."
pre-commit install

# Verify pre-commit installation
if pre-commit --version > /dev/null 2>&1; then
    echo "✅ Pre-commit hooks installed successfully!"
    echo "   Hooks will now run automatically on every commit."
else
    echo "❌ Error: Pre-commit installation failed."
    exit 1
fi

echo ""
echo "✅ Setup complete! You're ready to start working."
echo ""
echo "Note: Pre-commit hooks are now active and will:"
echo "  • Run code quality checks on tool files"
echo "  • Run tool functionality tests"
echo "  • Check for trailing whitespace and other common issues"
echo ""
echo "To manually run pre-commit on all files: pre-commit run --all-files"
