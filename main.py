"""
Main entry point for Gmail Scrubber
"""
import argparse
import sys
from gmail_scrubber import GmailScrubber


def main():
    parser = argparse.ArgumentParser(
        description='Gmail Scrubber - Organize your emails by priority'
    )
    
    parser.add_argument(
        '--max-emails',
        type=int,
        default=500,
        help='Maximum number of emails to fetch (default: 500)'
    )
    
    parser.add_argument(
        '--query',
        type=str,
        default='',
        help='Gmail search query (e.g., "is:unread", "from:example.com")'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='Output CSV filename (default: auto-generated with timestamp)'
    )
    
    parser.add_argument(
        '--no-export',
        action='store_true',
        help='Skip CSV export (just show summary)'
    )
    
    args = parser.parse_args()
    
    try:
        # Create scrubber
        scrubber = GmailScrubber()
        
        # Fetch emails
        scrubber.fetch_emails(max_emails=args.max_emails, query=args.query)
        
        # Show summary
        scrubber.get_summary()
        
        # Export to CSV
        if not args.no_export:
            csv_file = scrubber.export_to_csv(args.output)
            print(f"\n✓ Data exported successfully!")
            print(f"\nTo view in web UI, run:")
            print(f"  python web_ui.py {csv_file}")
        
        return 0
    
    except FileNotFoundError as e:
        print(f"\n✗ Error: {e}")
        print("\nTo set up Gmail API:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a new project or select existing")
        print("3. Enable Gmail API")
        print("4. Create OAuth 2.0 credentials (Desktop app)")
        print("5. Download credentials and save as 'credentials.json'")
        return 1
    
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
