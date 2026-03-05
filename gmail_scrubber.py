"""
Gmail Email Scrubber - Fetches and processes emails
"""
import base64
import os
import pandas as pd
from datetime import datetime
from email.utils import parsedate_to_datetime
from gmail_auth import GmailAuthenticator
from email_classifier import EmailClassifier
from config import BATCH_SIZE, OUTPUT_DIR, CSV_FILENAME


class GmailScrubber:
    """Scrubs Gmail inbox and organizes emails by priority"""
    
    def __init__(self):
        self.authenticator = GmailAuthenticator()
        self.service = None
        self.classifier = EmailClassifier()
        self.emails_data = []
    
    def connect(self):
        """Connect to Gmail API"""
        print("Authenticating with Gmail...")
        self.service = self.authenticator.get_service()
        print("✓ Successfully connected to Gmail")
    
    def get_header_value(self, headers, name):
        """Extract header value from email headers"""
        for header in headers:
            if header['name'].lower() == name.lower():
                return header['value']
        return None
    
    def decode_body(self, part):
        """Decode email body from base64"""
        if 'data' in part['body']:
            return base64.urlsafe_b64decode(part['body']['data']).decode('utf-8', errors='ignore')
        return ''
    
    def extract_email_data(self, message):
        """Extract relevant data from email message"""
        headers = message['payload']['headers']
        
        # Extract headers
        sender = self.get_header_value(headers, 'From') or 'Unknown'
        subject = self.get_header_value(headers, 'Subject') or 'No Subject'
        date_str = self.get_header_value(headers, 'Date')
        to = self.get_header_value(headers, 'To') or ''
        
        # Parse date
        try:
            date_obj = parsedate_to_datetime(date_str) if date_str else None
            date_formatted = date_obj.strftime('%Y-%m-%d %H:%M:%S') if date_obj else 'Unknown'
        except:
            date_formatted = 'Unknown'
        
        # Get snippet
        snippet = message.get('snippet', '')
        
        # Get labels
        labels = message.get('labelIds', [])
        
        # Extract message ID
        msg_id = message['id']
        thread_id = message.get('threadId', '')
        
        # Get size estimate
        size_estimate = message.get('sizeEstimate', 0)
        
        return {
            'message_id': msg_id,
            'thread_id': thread_id,
            'sender': sender,
            'to': to,
            'subject': subject,
            'date': date_formatted,
            'snippet': snippet[:200],  # Limit snippet length
            'labels': ','.join(labels),
            'size_bytes': size_estimate,
            'is_unread': 'UNREAD' in labels,
            'is_important': 'IMPORTANT' in labels,
            'is_starred': 'STARRED' in labels,
        }
    
    def fetch_emails(self, max_emails=500, query=''):
        """
        Fetch emails from Gmail
        
        Args:
            max_emails: Maximum number of emails to fetch
            query: Gmail search query (e.g., 'is:unread', 'from:example.com')
        """
        if not self.service:
            self.connect()
        
        print(f"\nFetching emails (max: {max_emails})...")
        if query:
            print(f"Query: {query}")
        
        all_messages = []
        page_token = None
        
        try:
            while len(all_messages) < max_emails:
                # Fetch message list
                results = self.service.users().messages().list(
                    userId='me',
                    maxResults=min(BATCH_SIZE, max_emails - len(all_messages)),
                    pageToken=page_token,
                    q=query
                ).execute()
                
                messages = results.get('messages', [])
                
                if not messages:
                    break
                
                all_messages.extend(messages)
                print(f"  Fetched {len(all_messages)} message IDs...")
                
                page_token = results.get('nextPageToken')
                if not page_token:
                    break
            
            print(f"✓ Found {len(all_messages)} emails")
            
            # Fetch full message details
            print("\nProcessing email details...")
            for i, msg in enumerate(all_messages):
                try:
                    message = self.service.users().messages().get(
                        userId='me',
                        id=msg['id'],
                        format='full'
                    ).execute()
                    
                    # Extract and classify
                    email_data = self.extract_email_data(message)
                    
                    # Classify email
                    priority, reason, score = self.classifier.classify_email(
                        email_data['sender'],
                        email_data['subject'],
                        email_data['snippet']
                    )
                    
                    email_data['priority'] = priority
                    email_data['priority_score'] = score
                    email_data['classification_reason'] = reason
                    email_data['sender_domain'] = self.classifier.extract_email_domain(email_data['sender'])
                    
                    self.emails_data.append(email_data)
                    
                    if (i + 1) % 10 == 0:
                        print(f"  Processed {i + 1}/{len(all_messages)} emails...")
                
                except Exception as e:
                    print(f"  Error processing message {msg['id']}: {e}")
                    continue
            
            print(f"✓ Successfully processed {len(self.emails_data)} emails")
            
        except Exception as e:
            print(f"Error fetching emails: {e}")
            raise
    
    def export_to_csv(self, filename=None):
        """Export email data to CSV"""
        if not self.emails_data:
            print("No email data to export")
            return None
        
        # Create output directory
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        
        # Generate filename
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{OUTPUT_DIR}/gmail_scrubbed_{timestamp}.csv"
        else:
            filename = f"{OUTPUT_DIR}/{filename}"
        
        # Create DataFrame
        df = pd.DataFrame(self.emails_data)
        
        # Sort by priority score (descending) and date
        df = df.sort_values(['priority_score', 'date'], ascending=[False, False])
        
        # Export to CSV
        df.to_csv(filename, index=False, encoding='utf-8')
        print(f"\n✓ Exported {len(df)} emails to: {filename}")
        
        return filename
    
    def get_summary(self):
        """Get summary statistics of processed emails"""
        if not self.emails_data:
            return "No emails processed yet"
        
        df = pd.DataFrame(self.emails_data)
        
        print("\n" + "="*60)
        print("EMAIL CLASSIFICATION SUMMARY")
        print("="*60)
        
        # Priority breakdown
        print("\nPriority Breakdown:")
        priority_counts = df['priority'].value_counts().sort_index()
        for priority, count in priority_counts.items():
            percentage = (count / len(df)) * 100
            print(f"  {priority:12s}: {count:5d} ({percentage:5.1f}%)")
        
        # Top domains
        print("\nTop 10 Sender Domains:")
        domain_counts = df['sender_domain'].value_counts().head(10)
        for domain, count in domain_counts.items():
            print(f"  {domain:30s}: {count:4d}")
        
        # Unread stats
        unread_count = df['is_unread'].sum()
        print(f"\nUnread Emails: {unread_count} ({(unread_count/len(df)*100):.1f}%)")
        
        # Priority unread
        print("\nUnread by Priority:")
        unread_by_priority = df[df['is_unread']].groupby('priority').size()
        for priority, count in unread_by_priority.items():
            print(f"  {priority:12s}: {count:5d}")
        
        print("="*60 + "\n")
        
        return df
    
    def get_emails_by_priority(self, priority_level):
        """Get all emails of a specific priority level"""
        df = pd.DataFrame(self.emails_data)
        return df[df['priority'] == priority_level]
    
    def get_message_ids_by_priority(self, priority_level):
        """Get message IDs for emails of a specific priority (for bulk operations)"""
        emails = self.get_emails_by_priority(priority_level)
        return emails['message_id'].tolist()
