# Quick Start Guide

## First Time Setup (5 minutes)

### Step 1: Install Dependencies

```bash
# Option A: Use setup script (recommended)
bash setup.sh

# Option B: Manual installation
pip install -r requirements.txt
```

### Step 2: Get Gmail API Credentials

1. Visit [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or use existing)
3. Click "Enable APIs and Services"
4. Search for "Gmail API" and enable it
5. Go to "Credentials" → "Create Credentials" → "OAuth 2.0 Client ID"
6. If prompted, configure OAuth consent screen:
   - User Type: External
   - App name: Gmail Scrubber
   - Add your email as test user
7. Create credentials:
   - Application type: **Desktop app**
   - Name: Gmail Scrubber
8. Download the JSON file
9. Rename it to `credentials.json` and place in project root

### Step 3: Run Your First Scrub

```bash
# Test with 50 emails first
python main.py --max-emails 50

# You'll be prompted to authorize in browser - click Allow
# Check the output folder for CSV file
```

### Step 4: View Results

```bash
# Start web UI with your CSV file
python web_ui.py output/gmail_scrubbed_*.csv

# Open browser to http://localhost:5000
```

## Common Use Cases

### 1️⃣ Find Important Signup Emails

```bash
# Search for verification and signup emails
python main.py --query "subject:(verify OR verification OR signup OR activate)"
```

### 2️⃣ Clean Up Newsletters

```bash
# Find low priority promotional emails
python main.py --max-emails 1000

# Then in web UI:
# - Filter by "LOW" priority
# - Export message IDs
# - Use bulk_operations.py to delete/archive
```

### 3️⃣ Organize Old Emails

```bash
# Fetch emails from last year
python main.py --query "after:2023/01/01 before:2024/01/01" --max-emails 2000
```

### 4️⃣ Delete Spam

```bash
# First, scrub emails
python main.py --max-emails 500

# Then delete spam (dry run first!)
python bulk_operations.py output/gmail_scrubbed_*.csv --priority SPAM --operation trash

# Actually delete (be careful!)
python bulk_operations.py output/gmail_scrubbed_*.csv --priority SPAM --operation trash --execute
```

## Customization Examples

### Add Your Workplace Domain

Edit `config.py`:

```python
HIGH_PRIORITY_DOMAINS = {
    # ... existing domains ...
    'mycompany.com',  # Add your workplace
}
```

### Add Your Bank

```python
CRITICAL_DOMAINS = {
    # ... existing domains ...
    'mybank.com',  # Add your bank
}
```

### Mark Specific Newsletters as Low Priority

```python
LOW_PRIORITY_KEYWORDS = [
    # ... existing keywords ...
    'weekly digest',
    'daily brief',
    'your newsletter name',
]
```

## Pro Tips

### 🎯 Start Small
Always test with `--max-emails 50` first to verify classification accuracy

### 🔍 Use Gmail Search
Leverage Gmail's powerful search syntax:
- `is:unread` - Only unread emails
- `has:attachment` - Emails with attachments
- `from:@domain.com` - From specific domain
- `older_than:1y` - Older than 1 year
- `larger:5M` - Larger than 5MB

### 📊 Review Before Deleting
1. Export to CSV
2. Review in Excel/Google Sheets
3. Verify classification accuracy
4. Then perform bulk operations

### 🔄 Regular Maintenance
Run weekly to keep inbox organized:
```bash
# Add to crontab for weekly cleanup
0 9 * * 1 cd /path/to/GMAIL-SCRUBBER && python main.py --max-emails 500
```

### 🎨 Filter Combinations
In web UI, combine filters:
- Priority: LOW
- Unread only: ✓
- Domain: linkedin

### 💾 Backup First
Before bulk delete/trash operations:
1. Use Gmail Takeout to backup
2. Or test with `--operation archive` first (safer than delete)

## Troubleshooting

### "Invalid credentials"
- Delete `token.json` and re-run
- Verify `credentials.json` is correct

### "API not enabled"
- Go to Google Cloud Console
- Enable Gmail API for your project

### "Permission denied"
- Make sure you selected correct Google account
- Check that Gmail API scopes are approved

### CSV won't load
```bash
# Use full path
python web_ui.py /full/path/to/output/gmail_scrubbed_20240304_120000.csv
```

## Workflow Examples

### Weekly Cleanup Routine

```bash
# 1. Fetch last week's emails
python main.py --query "newer_than:7d" --max-emails 1000

# 2. View in UI
python web_ui.py output/gmail_scrubbed_*.csv

# 3. Archive newsletters
python bulk_operations.py output/gmail_scrubbed_*.csv \
    --priority LOW \
    --operation archive \
    --execute

# 4. Trash spam
python bulk_operations.py output/gmail_scrubbed_*.csv \
    --priority SPAM \
    --operation trash \
    --execute
```

### Find Important Docs

```bash
# Search for important keywords
python main.py --query "subject:(receipt OR invoice OR contract OR agreement OR tax)"

# Review CRITICAL and HIGH priority results
```

### Organize by Service

```bash
# Label all Netflix emails
python main.py --query "from:@netflix.com"
python bulk_operations.py output/gmail_scrubbed_*.csv \
    --operation label \
    --label "Streaming/Netflix" \
    --execute
```

## Need Help?

- Check [README.md](README.md) for full documentation
- Review `config.py` for classification rules
- Test with small batches first
- Use dry-run mode before executing bulk operations

---

Happy scrubbing! 🧹✨
