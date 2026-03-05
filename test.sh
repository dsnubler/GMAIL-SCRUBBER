#!/bin/bash

# Gmail Scrubber - Test Script
# This script tests the basic functionality without Gmail authentication

echo "=========================================="
echo "Testing Gmail Scrubber Components"
echo "=========================================="
echo ""

# Test 1: Check Python and dependencies
echo "Test 1: Checking Python installation..."
python3 --version
if [ $? -eq 0 ]; then
    echo "✓ Python 3 is installed"
else
    echo "✗ Python 3 not found"
    exit 1
fi
echo ""

# Test 2: Validate Python files
echo "Test 2: Validating Python syntax..."
for file in *.py; do
    if [ -f "$file" ]; then
        python3 -m py_compile "$file" 2>/dev/null
        if [ $? -eq 0 ]; then
            echo "  ✓ $file"
        else
            echo "  ✗ $file has syntax errors"
        fi
    fi
done
echo ""

# Test 3: Test email classifier (no auth needed)
echo "Test 3: Testing email classification..."
python3 -c "
from email_classifier import EmailClassifier

classifier = EmailClassifier()
priority, reason, score = classifier.classify_email(
    'noreply@irs.gov',
    'Important Tax Information',
    'Your tax return...'
)

print(f'Test classification result:')
print(f'  Priority: {priority}')
print(f'  Reason: {reason}')
print(f'  Score: {score}')

assert priority == 'CRITICAL', 'IRS email should be CRITICAL'
print('✓ Classification test passed!')
"
echo ""

# Test 4: Check required files
echo "Test 4: Checking required files..."
required_files=(
    "config.py"
    "gmail_auth.py"
    "gmail_scrubber.py"
    "email_classifier.py"
    "main.py"
    "web_ui.py"
    "bulk_operations.py"
    "requirements.txt"
)

all_present=true
for file in "${required_files[@]}"; do
    if [ -f "$file" ]; then
        echo "  ✓ $file"
    else
        echo "  ✗ $file missing"
        all_present=false
    fi
done
echo ""

# Test 5: Check credentials setup
echo "Test 5: Checking credentials..."
if [ -f "credentials.json" ]; then
    echo "✓ credentials.json found (ready to use)"
elif [ -f "credentials.json.example" ]; then
    echo "⚠  credentials.json.example found"
    echo "   Please download your credentials from Google Cloud Console"
    echo "   and save as credentials.json"
else
    echo "⚠  No credentials file found"
    echo "   See QUICKSTART.md for setup instructions"
fi
echo ""

# Summary
echo "=========================================="
echo "Test Summary"
echo "=========================================="
if [ "$all_present" = true ]; then
    echo "✓ All core files present"
    echo ""
    echo "Next steps:"
    echo "1. Set up Gmail API credentials (see QUICKSTART.md)"
    echo "2. Run: python main.py --max-emails 50"
    echo "3. View results: python web_ui.py output/gmail_scrubbed_*.csv"
else
    echo "✗ Some files are missing"
    echo "Please ensure all files were created correctly"
fi
echo ""
