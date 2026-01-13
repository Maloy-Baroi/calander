#!/bin/bash

# Quick Start Script for Calendar Application
# This script helps you get started quickly

set -e

echo "================================================"
echo "  Calendar Application - Quick Start"
echo "================================================"
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Check if Poetry is installed
if ! command -v poetry &> /dev/null; then
    echo ""
    echo "Poetry not found. Installing Poetry..."
    curl -sSL https://install.python-poetry.org | python3 -
    export PATH="$HOME/.local/bin:$PATH"
fi

echo ""
echo "Installing dependencies..."
poetry install

# Check if .env exists, if not create from example
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file from .env.example..."
    cp .env.example .env
    
    # Generate a secure secret key
    secret_key=$(python3 -c "import secrets; print(secrets.token_hex(32))")
    
    # Update the secret key in .env
    if [[ "$OSTYPE" == "darwin"* ]]; then
        sed -i '' "s/your-secret-key-change-in-production-use-a-secure-random-key-here/$secret_key/" .env
    else
        sed -i "s/your-secret-key-change-in-production-use-a-secure-random-key-here/$secret_key/" .env
    fi
    
    echo "✓ .env file created with secure SECRET_KEY"
fi

echo ""
echo "================================================"
echo "  Setup Complete!"
echo "================================================"
echo ""
echo "To start the application, run:"
echo "  poetry run uvicorn app.main:app --reload"
echo ""
echo "Or use the Makefile:"
echo "  make dev"
echo ""
echo "The API will be available at:"
echo "  http://localhost:8000"
echo "  http://localhost:8000/docs (Swagger UI)"
echo ""
echo "Default database: SQLite (calendar.db)"
echo "For PostgreSQL, update DATABASE_URL in .env"
echo ""
