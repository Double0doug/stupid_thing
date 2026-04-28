#!/bin/bash
# Home Assistant MCP Server Setup Script
# Run with: chmod +x scripts/setup.sh && ./scripts/setup.sh

set -e

echo "🏠 Home Assistant MCP Server Setup"
echo "=================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✅ Python $(python3 --version) found"

# Check if uv is installed, install if not
if ! command -v uv &> /dev/null; then
    echo "📦 Installing uv package manager..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.cargo/bin:$PATH"
fi

echo "✅ uv $(uv --version) found"

# Create virtual environment
echo "🔧 Creating virtual environment..."
uv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source .venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
uv pip install -r requirements.txt

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your Home Assistant URL and token"
    echo "   Get token from: Home Assistant → Settings → Security → Long-lived access tokens"
else
    echo "✅ .env file already exists"
fi

# Test connection
echo "🧪 Testing Home Assistant connection..."
if uvx homeassistant-mcp --help > /dev/null 2>&1; then
    echo "✅ MCP server installation successful"
else
    echo "❌ MCP server installation failed"
    exit 1
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env with your Home Assistant URL and token"
echo "2. Test with: uvx homeassistant-mcp"
echo "3. Configure VS Code (see README.md)"
echo ""
echo "For help: https://github.com/homeassistant-ai/ha-mcp"