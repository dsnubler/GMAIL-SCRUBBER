"""
Example script showing how to use the Gmail Scrubber programmatically
"""
from gmail_scrubber import GmailScrubber
from email_classifier import EmailClassifier
import pandas as pd


def example_basic_scrub():
    """Basic example: Scrub 100 emails and export"""
    print("="*60)
    print("Example 1: Basic Email Scrubbing")
    print("="*60)
    
    scrubber = GmailScrubber()
    scrubber.fetch_emails(max_emails=100)
    scrubber.get_summary()
    scrubber.export_to_csv('example_output.csv')


def example_unread_only():
    """Example: Process only unread emails"""
    print("\n" + "="*60)
    print("Example 2: Unread Emails Only")
    print("="*60)
    
    scrubber = GmailScrubber()
    scrubber.fetch_emails(max_emails=200, query='is:unread')
    scrubber.get_summary()
    
    # Get unread important emails
    df = pd.DataFrame(scrubber.emails_data)
    important_unread = df[(df['is_unread']) & (df['priority'].isin(['CRITICAL', 'HIGH']))]
    
    print(f"\n📬 Found {len(important_unread)} important unread emails:")
    for _, email in important_unread.iterrows():
        print(f"  [{email['priority']}] {email['sender']}: {email['subject']}")


def example_find_signups():
    """Example: Find signup and verification emails"""
    print("\n" + "="*60)
    print("Example 3: Find Signup & Verification Emails")
    print("="*60)
    
    query = 'subject:(verify OR verification OR signup OR "activate your account" OR "confirm your email")'
    
    scrubber = GmailScrubber()
    scrubber.fetch_emails(max_emails=500, query=query)
    
    df = pd.DataFrame(scrubber.emails_data)
    
    print(f"\n✉️  Found {len(df)} signup/verification emails")
    print("\nTop domains:")
    print(df['sender_domain'].value_counts().head(10))


def example_old_emails():
    """Example: Process old emails from last year"""
    print("\n" + "="*60)
    print("Example 4: Clean Up Old Emails")
    print("="*60)
    
    query = 'before:2024/01/01 after:2023/01/01'
    
    scrubber = GmailScrubber()
    scrubber.fetch_emails(max_emails=1000, query=query)
    scrubber.get_summary()
    
    # Get low priority old emails (candidates for deletion)
    df = pd.DataFrame(scrubber.emails_data)
    deletable = df[df['priority'].isin(['LOW', 'SPAM'])]
    
    print(f"\n🗑️  {len(deletable)} low priority/spam emails from 2023")
    print("   These are candidates for deletion")


def example_custom_classification():
    """Example: Test classification on specific emails"""
    print("\n" + "="*60)
    print("Example 5: Test Email Classification")
    print("="*60)
    
    classifier = EmailClassifier()
    
    # Test various email types
    test_emails = [
        ('noreply@irs.gov', 'Tax Return Information', 'Your tax return status...'),
        ('no-reply@netflix.com', 'Your Netflix subscription', 'Your payment is due...'),
        ('newsletter@example.com', 'Weekly Newsletter - Special Offer!', 'Unsubscribe here...'),
        ('notifications@linkedin.com', 'You have 5 new connections', 'See who...'),
        ('winner@lottery.scam', 'CONGRATULATIONS YOU WON!!!', 'Claim your prize now...'),
    ]
    
    print("\nClassification Results:\n")
    for sender, subject, snippet in test_emails:
        priority, reason, score = classifier.classify_email(sender, subject, snippet)
        print(f"From: {sender}")
        print(f"Subject: {subject}")
        print(f"→ Priority: {priority} (Score: {score})")
        print(f"→ Reason: {reason}")
        print()


def example_priority_analysis():
    """Example: Analyze emails by priority"""
    print("\n" + "="*60)
    print("Example 6: Priority Analysis")
    print("="*60)
    
    scrubber = GmailScrubber()
    scrubber.fetch_emails(max_emails=500)
    
    df = pd.DataFrame(scrubber.emails_data)
    
    # Analyze each priority level
    for priority in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'SPAM']:
        priority_emails = df[df['priority'] == priority]
        
        if len(priority_emails) > 0:
            print(f"\n📊 {priority} Priority ({len(priority_emails)} emails):")
            print("   Top 5 domains:")
            for domain, count in priority_emails['sender_domain'].value_counts().head(5).items():
                print(f"     • {domain}: {count}")


def example_export_by_domain():
    """Example: Export emails grouped by domain"""
    print("\n" + "="*60)
    print("Example 7: Export Emails by Domain")
    print("="*60)
    
    scrubber = GmailScrubber()
    scrubber.fetch_emails(max_emails=500)
    
    df = pd.DataFrame(scrubber.emails_data)
    
    # Get top 5 domains
    top_domains = df['sender_domain'].value_counts().head(5)
    
    for domain, count in top_domains.items():
        domain_emails = df[df['sender_domain'] == domain]
        filename = f"output/emails_from_{domain.replace('.', '_')}.csv"
        domain_emails.to_csv(filename, index=False)
        print(f"✓ Exported {count} emails from {domain} to {filename}")


if __name__ == '__main__':
    print("\n🚀 Gmail Scrubber - Usage Examples\n")
    
    # Uncomment the examples you want to run
    
    # example_basic_scrub()
    # example_unread_only()
    # example_find_signups()
    # example_old_emails()
    example_custom_classification()  # This one doesn't need Gmail auth
    # example_priority_analysis()
    # example_export_by_domain()
    
    print("\n✅ Examples completed!")
    print("\nTo run other examples, edit this file and uncomment the desired example.")
