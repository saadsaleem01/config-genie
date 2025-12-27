#!/bin/bash
# Script to publish config-genie to PyPI

set -e

echo "🚀 Publishing config-genie to PyPI"
echo ""

# Check if we're in the right directory
if [ ! -f "setup.py" ]; then
    echo "❌ Error: setup.py not found. Run this script from the project root."
    exit 1
fi

# Clean previous builds
echo "🧹 Cleaning previous builds..."
rm -rf build/ dist/ *.egg-info

# Build package
echo "📦 Building package..."
python3 -m build

# Check if build was successful
if [ ! -d "dist" ]; then
    echo "❌ Error: Build failed. dist/ directory not found."
    exit 1
fi

echo ""
echo "✅ Build successful!"
echo ""
echo "Files created:"
ls -lh dist/
echo ""

# Ask for confirmation
read -p "Do you want to upload to PyPI? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Upload cancelled."
    exit 0
fi

# Upload to PyPI
echo "📤 Uploading to PyPI..."
python3 -m twine upload dist/*

echo ""
echo "✅ Successfully published to PyPI!"
echo ""
echo "Next steps:"
echo "1. Create a git tag: git tag v$(python3 -c 'import setup; print(setup.__version__)' 2>/dev/null || echo 'X.X.X')"
echo "2. Push tag: git push origin --tags"
echo "3. Create GitHub release"

