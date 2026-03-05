# 📧 GMAIL SCRUBBER

Intelligent Gmail organizer that automatically classifies and prioritizes your emails based on sender domains, content analysis, and business importance. Perfect for cleaning up bloated inboxes and finding important documents buried in subscription spam.

## ✨ Features

- **Smart Classification**: Automatically categorizes emails into 5 priority levels:
  - 🔴 **CRITICAL**: Government (.gov), Education (.edu), Financial institutions, Legal
  - 🟠 **HIGH**: Major services (Netflix, Spotify, Amazon), Utilities, Insurance
  - 🟡 **MEDIUM**: Business emails, Account signups, Verification emails
  - 🔵 **LOW**: Newsletters, Promotions, Marketing
  - ⚫ **SPAM**: Detected spam and unwanted content

- **Domain Intelligence**: Uses domain analysis to identify important senders
- **CSV Export**: Export classified emails to CSV for easy analysis
- **Web Dashboard**: Beautiful web UI to view, filter, and export emails
- **Bulk Operations**: Get message IDs for mass deletion or labeling
- **Customizable**: Easy to add your own domain rules and priorities

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.8+
- Gmail account
- Google Cloud Project with Gmail API enabled

### 2. Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd GMAIL-SCRUBBER

# Install dependencies
pip install -r requirements.txt
```

### 3. Set Up Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the **Gmail API**
4. Go to **Credentials** → **Create Credentials** → **OAuth 2.0 Client ID**
5. Choose **Desktop app** as application type
6. Download the credentials JSON file
7. Save it as `credentials.json` in the project root directory

### 4. Run the Scrubber

```bash
# Fetch and classify your emails
python main.py

# Options:
python main.py --max-emails 1000              # Fetch up to 1000 emails
python main.py --query "is:unread"            # Only unread emails
python main.py --query "after:2024/01/01"     # Emails after a date
python main.py --output my_emails.csv         # Custom output filename
```

### 5. View in Web UI

```bash
# Start the web dashboard
python web_ui.py output/gmail_scrubbed_YYYYMMDD_HHMMSS.csv

# Open browser to: http://localhost:5000
```

## 📊 Example Output

```
EMAIL CLASSIFICATION SUMMARY
============================================================

Priority Breakdown:
  CRITICAL    :    45 (  4.5%)
  HIGH        :   123 ( 12.3%)
  MEDIUM      :   456 ( 45.6%)
  LOW         :   321 ( 32.1%)
  SPAM        :    55 (  5.5%)

Top 10 Sender Domains:
  netflix.com                   :   23
  github.com                    :   45
  amazon.com                    :   67
  linkedin.com                  :   34
  ...

Unread Emails: 234 (23.4%)
============================================================
```

## 🎯 Customization

Edit `config.py` to customize classification rules:

```python
# Add your important domains
HIGH_PRIORITY_DOMAINS = {
    'mycompany.com',        # Your workplace
    'your-bank.com',        # Your bank
    'important-service.com' # Any service you use
}

# Add spam keywords
SPAM_INDICATORS = [
    'your custom spam keyword',
    'another spam phrase'
]
```

## 🔧 Advanced Usage

### Filter by Query

Use Gmail search syntax:

```bash
# Unread emails only
python main.py --query "is:unread"

# Emails from specific domain
python main.py --query "from:@example.com"

# Emails with attachments
python main.py --query "has:attachment"

# Date range
python main.py --query "after:2024/01/01 before:2024/12/31"

# Combine filters
python main.py --query "is:unread has:attachment after:2024/01/01"
```

### Export Specific Priority Levels

In the web UI, you can:
- Filter by priority level
- Export filtered results to CSV
- Get message IDs for bulk Gmail operations
- View detailed classification reasons

### Bulk Delete Spam

```python
from gmail_scrubber import GmailScrubber
from gmail_auth import GmailAuthenticator

scrubber = GmailScrubber()
scrubber.fetch_emails(max_emails=500)

# Get spam message IDs
spam_ids = scrubber.get_message_ids_by_priority('SPAM')
print(f"Found {len(spam_ids)} spam emails")

# Use Gmail API to bulk delete (add this functionality as needed)
```

## 📁 Project Structure

```
GMAIL-SCRUBBER/
├── main.py                 # Main entry point
├── gmail_auth.py          # Gmail API authentication
├── gmail_scrubber.py      # Email fetching and processing
├── email_classifier.py    # Classification logic
├── web_ui.py             # Flask web dashboard
├── config.py             # Configuration and rules
├── requirements.txt      # Python dependencies
├── credentials.json      # Gmail API credentials (you provide)
├── token.json           # OAuth token (auto-generated)
└── output/              # CSV exports directory
    └── gmail_scrubbed_*.csv
```

## 🔐 Privacy & Security

- All processing happens **locally** on your machine
- Your emails are **never** sent to any external server
- OAuth tokens are stored locally in `token.json`
- Add `credentials.json` and `token.json` to `.gitignore` (already done)

## 🛠 Troubleshooting

### "Credentials file not found"
Download credentials from Google Cloud Console and save as `credentials.json`

### "Access denied" or "Insufficient permissions"
Make sure Gmail API is enabled in your Google Cloud project

### "Token expired"
Delete `token.json` and run the script again to re-authenticate

### CSV not loading in Web UI
Make sure to provide the full path to the CSV file:
```bash
python web_ui.py output/gmail_scrubbed_20240304_120000.csv
```

## 🎨 Web UI Features

- **Real-time filtering** by priority, domain, and read status
- **Color-coded priority badges** for easy scanning
- **Export capabilities** for each priority level
- **Message ID extraction** for bulk Gmail operations
- **Mobile-responsive** design

## 📝 License

MIT License - feel free to use and modify!

## 🤝 Contributing

Contributions welcome! Feel free to:
- Add new domain classification rules
- Improve the classification algorithm
- Add new features to the web UI
- Fix bugs or improve documentation

## 💡 Tips

1. **Start small**: Test with `--max-emails 100` first
2. **Use queries**: Filter emails before classification to focus on specific areas
3. **Review classifications**: Check the CSV to verify accuracy
4. **Customize domains**: Add your frequently used services to HIGH_PRIORITY_DOMAINS
5. **Back up first**: This tool doesn't delete anything automatically, but always good to be safe!

## 🎯 Next Steps

After classifying your emails:
1. Review SPAM and LOW priority emails for potential deletions
2. Add important sender domains to your configuration
3. Use message IDs for bulk operations in Gmail
4. Set up filters in Gmail based on insights
5. Re-run weekly to keep inbox organized

---

**Made with ❤️ for inbox zero enthusiasts**
