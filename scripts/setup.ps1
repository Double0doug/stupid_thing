# Home Assistant MCP Server Setup Script for Windows
# Run with: .\scripts\setup.ps1

param(
    [switch]$SkipEnvCheck,
    [switch]$Force
)

Write-Host "Home Assistant MCP Server Setup (Windows)" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan

# Check if Python is installed
try {
    $pythonVersion = python --version 2>$null
    if ($LASTEXITCODE -ne 0) {
        $pythonVersion = python3 --version 2>$null
    }
    Write-Host "OK $pythonVersion found" -ForegroundColor Green
}
catch {
    Write-Host "ERROR: Python 3.8+ is required but not found. Please install Python from https://python.org" -ForegroundColor Red
    exit 1
}

# Check if uv is installed
try {
    $uvVersion = uv --version 2>$null
    Write-Host "OK $uvVersion found" -ForegroundColor Green
}
catch {
    Write-Host "Installing uv package manager..." -ForegroundColor Yellow
    try {
        powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
        $env:Path = $env:Path + ";$env:USERPROFILE\.cargo\bin"
        $uvVersion = uv --version 2>$null
        Write-Host "OK $uvVersion installed" -ForegroundColor Green
    }
    catch {
        Write-Host "ERROR: Failed to install uv. Please install manually from https://github.com/astral-sh/uv" -ForegroundColor Red
        exit 1
    }
}

# Create virtual environment
Write-Host "Creating virtual environment..." -ForegroundColor Yellow
try {
    uv venv
    Write-Host "OK: Virtual environment created" -ForegroundColor Green
}
catch {
    Write-Host "ERROR: Failed to create virtual environment" -ForegroundColor Red
    exit 1
}

# Install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Yellow
try {
    uv pip install git+https://github.com/homeassistant-ai/ha-mcp.git
    Write-Host "OK: Dependencies installed" -ForegroundColor Green
}
catch {
    Write-Host "ERROR: Failed to install dependencies" -ForegroundColor Red
    exit 1
}

# Check .env file
if (!(Test-Path .env) -or $Force) {
    Write-Host "Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item .env.example .env -Force
    Write-Host "WARNING: Please edit .env file with your Home Assistant URL and token" -ForegroundColor Yellow
    Write-Host "   Get token from: Home Assistant -> Profile -> Long-lived access tokens" -ForegroundColor Yellow
}
else {
    Write-Host "OK: .env file already exists" -ForegroundColor Green
}

# Test MCP server
Write-Host "Testing MCP server installation..." -ForegroundColor Yellow
try {
    $testOutput = uvx ha-mcp --help 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "OK: MCP server installation successful" -ForegroundColor Green
    }
    else {
        throw "Command failed"
    }
}
catch {
    Write-Host "ERROR: MCP server test failed" -ForegroundColor Red
    exit 1
}

Write-Host "" -ForegroundColor White
Write-Host "SUCCESS: Setup complete!" -ForegroundColor Green
Write-Host "" -ForegroundColor White
Write-Host "Next steps:" -ForegroundColor White
Write-Host "1. Edit .env with your Home Assistant URL and token" -ForegroundColor White
Write-Host "2. Test with: uvx homeassistant-mcp" -ForegroundColor White
Write-Host "3. Configure VS Code (see README.md)" -ForegroundColor White
Write-Host "" -ForegroundColor White
Write-Host "For help: https://github.com/homeassistant-ai/ha-mcp" -ForegroundColor White