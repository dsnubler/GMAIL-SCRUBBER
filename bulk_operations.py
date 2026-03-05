"""
Bulk operations on emails - delete, archive, label, etc.
"""
import argparse
import sys
import pandas as pd
from gmail_auth import GmailAuthenticator


class BulkEmailOperations:
    """Perform bulk operations on Gmail messages"""
    
    def __init__(self):
        self.authenticator = GmailAuthenticator()
        self.service = None
    
    def connect(self):
        """Connect to Gmail API"""
        print("Authenticating with Gmail...")
        self.service = self.authenticator.get_service()
        print("✓ Successfully connected to Gmail")
    
    def delete_messages(self, message_ids, dry_run=True):
        """
        Delete multiple messages
        
        Args:
            message_ids: List of message IDs to delete
            dry_run: If True, only show what would be deleted
        """
        if not self.service:
            self.connect()
        
        print(f"\n{'DRY RUN - ' if dry_run else ''}Deleting {len(message_ids)} messages...")
        
        if dry_run:
            print(f"✓ Would delete {len(message_ids)} messages")
            print("  Run with --execute to actually delete")
            return
        
        # Batch delete (max 1000 at a time)
        batch_size = 1000
        deleted_count = 0
        
        for i in range(0, len(message_ids), batch_size):
            batch = message_ids[i:i + batch_size]
            
            try:
                # Use batchDelete for efficiency
                self.service.users().messages().batchDelete(
                    userId='me',
                    body={'ids': batch}
                ).execute()
                
                deleted_count += len(batch)
                print(f"  Deleted {deleted_count}/{len(message_ids)} messages...")
            
            except Exception as e:
                print(f"  Error deleting batch: {e}")
                continue
        
        print(f"✓ Successfully deleted {deleted_count} messages")
    
    def trash_messages(self, message_ids, dry_run=True):
        """
        Move multiple messages to trash (can be recovered)
        
        Args:
            message_ids: List of message IDs to trash
            dry_run: If True, only show what would be trashed
        """
        if not self.service:
            self.connect()
        
        print(f"\n{'DRY RUN - ' if dry_run else ''}Trashing {len(message_ids)} messages...")
        
        if dry_run:
            print(f"✓ Would trash {len(message_ids)} messages")
            print("  Run with --execute to actually trash")
            return
        
        trashed_count = 0
        
        for msg_id in message_ids:
            try:
                self.service.users().messages().trash(
                    userId='me',
                    id=msg_id
                ).execute()
                
                trashed_count += 1
                
                if trashed_count % 10 == 0:
                    print(f"  Trashed {trashed_count}/{len(message_ids)} messages...")
            
            except Exception as e:
                print(f"  Error trashing message {msg_id}: {e}")
                continue
        
        print(f"✓ Successfully trashed {trashed_count} messages")
    
    def add_label(self, message_ids, label_name, dry_run=True):
        """
        Add a label to multiple messages
        
        Args:
            message_ids: List of message IDs
            label_name: Name of label to add
            dry_run: If True, only show what would be labeled
        """
        if not self.service:
            self.connect()
        
        print(f"\n{'DRY RUN - ' if dry_run else ''}Adding label '{label_name}' to {len(message_ids)} messages...")
        
        if dry_run:
            print(f"✓ Would label {len(message_ids)} messages")
            print("  Run with --execute to actually add label")
            return
        
        # Get or create label
        label_id = self._get_or_create_label(label_name)
        
        labeled_count = 0
        
        for msg_id in message_ids:
            try:
                self.service.users().messages().modify(
                    userId='me',
                    id=msg_id,
                    body={'addLabelIds': [label_id]}
                ).execute()
                
                labeled_count += 1
                
                if labeled_count % 10 == 0:
                    print(f"  Labeled {labeled_count}/{len(message_ids)} messages...")
            
            except Exception as e:
                print(f"  Error labeling message {msg_id}: {e}")
                continue
        
        print(f"✓ Successfully labeled {labeled_count} messages")
    
    def _get_or_create_label(self, label_name):
        """Get label ID or create if doesn't exist"""
        # Get existing labels
        results = self.service.users().labels().list(userId='me').execute()
        labels = results.get('labels', [])
        
        # Check if label exists
        for label in labels:
            if label['name'] == label_name:
                return label['id']
        
        # Create new label
        label_object = {
            'name': label_name,
            'labelListVisibility': 'labelShow',
            'messageListVisibility': 'show'
        }
        
        created_label = self.service.users().labels().create(
            userId='me',
            body=label_object
        ).execute()
        
        print(f"  Created new label: {label_name}")
        return created_label['id']
    
    def archive_messages(self, message_ids, dry_run=True):
        """
        Archive multiple messages (remove from inbox)
        
        Args:
            message_ids: List of message IDs to archive
            dry_run: If True, only show what would be archived
        """
        if not self.service:
            self.connect()
        
        print(f"\n{'DRY RUN - ' if dry_run else ''}Archiving {len(message_ids)} messages...")
        
        if dry_run:
            print(f"✓ Would archive {len(message_ids)} messages")
            print("  Run with --execute to actually archive")
            return
        
        archived_count = 0
        
        for msg_id in message_ids:
            try:
                self.service.users().messages().modify(
                    userId='me',
                    id=msg_id,
                    body={'removeLabelIds': ['INBOX']}
                ).execute()
                
                archived_count += 1
                
                if archived_count % 10 == 0:
                    print(f"  Archived {archived_count}/{len(message_ids)} messages...")
            
            except Exception as e:
                print(f"  Error archiving message {msg_id}: {e}")
                continue
        
        print(f"✓ Successfully archived {archived_count} messages")


def load_message_ids_from_csv(csv_file, priority_filter=None):
    """Load message IDs from CSV file"""
    df = pd.read_csv(csv_file)
    
    if priority_filter:
        df = df[df['priority'] == priority_filter]
    
    return df['message_id'].tolist()


def main():
    parser = argparse.ArgumentParser(
        description='Bulk operations on Gmail messages'
    )
    
    parser.add_argument(
        'csv_file',
        help='CSV file from gmail scrubber'
    )
    
    parser.add_argument(
        '--priority',
        choices=['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'SPAM'],
        help='Filter by priority level'
    )
    
    parser.add_argument(
        '--operation',
        choices=['delete', 'trash', 'archive', 'label'],
        required=True,
        help='Operation to perform'
    )
    
    parser.add_argument(
        '--label',
        help='Label name (required for label operation)'
    )
    
    parser.add_argument(
        '--execute',
        action='store_true',
        help='Actually execute the operation (default is dry-run)'
    )
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.operation == 'label' and not args.label:
        print("Error: --label is required for label operation")
        return 1
    
    try:
        # Load message IDs
        print(f"Loading message IDs from {args.csv_file}...")
        if args.priority:
            print(f"Filtering by priority: {args.priority}")
        
        message_ids = load_message_ids_from_csv(args.csv_file, args.priority)
        print(f"✓ Loaded {len(message_ids)} message IDs")
        
        if len(message_ids) == 0:
            print("No messages found matching criteria")
            return 0
        
        # Confirm operation
        if args.execute:
            print("\n" + "="*60)
            print("⚠️  WARNING: This will perform ACTUAL changes to your Gmail!")
            print("="*60)
            response = input(f"\nReally {args.operation} {len(message_ids)} messages? (yes/no): ")
            if response.lower() != 'yes':
                print("Aborted")
                return 0
        
        # Perform operation
        ops = BulkEmailOperations()
        
        if args.operation == 'delete':
            ops.delete_messages(message_ids, dry_run=not args.execute)
        elif args.operation == 'trash':
            ops.trash_messages(message_ids, dry_run=not args.execute)
        elif args.operation == 'archive':
            ops.archive_messages(message_ids, dry_run=not args.execute)
        elif args.operation == 'label':
            ops.add_label(message_ids, args.label, dry_run=not args.execute)
        
        return 0
    
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
