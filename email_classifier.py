"""
Email classifier - categorizes emails by domain and content
"""
import re
import tldextract
from config import (
    PRIORITY_LEVELS, CRITICAL_DOMAINS, HIGH_PRIORITY_DOMAINS,
    MEDIUM_PRIORITY_KEYWORDS, LOW_PRIORITY_KEYWORDS, SPAM_INDICATORS
)


class EmailClassifier:
    """Classifies emails based on sender domain and content"""
    
    def __init__(self):
        self.priority_levels = PRIORITY_LEVELS
    
    def extract_email_domain(self, email_address):
        """Extract domain from email address"""
        if not email_address:
            return None
        
        # Extract email if in format "Name <email@domain.com>"
        email_match = re.search(r'<(.+?)>', email_address)
        if email_match:
            email_address = email_match.group(1)
        
        # Get domain
        parts = email_address.split('@')
        if len(parts) == 2:
            return parts[1].lower()
        return None
    
    def get_domain_info(self, domain):
        """Get detailed domain information using tldextract"""
        if not domain:
            return None
        
        extracted = tldextract.extract(domain)
        return {
            'subdomain': extracted.subdomain,
            'domain': extracted.domain,
            'suffix': extracted.suffix,
            'full_domain': f"{extracted.domain}.{extracted.suffix}",
            'registered_domain': extracted.registered_domain
        }
    
    def classify_by_domain(self, sender_email):
        """Classify email priority based on sender domain"""
        domain = self.extract_email_domain(sender_email)
        if not domain:
            return 'MEDIUM', 'Unknown sender'
        
        domain_info = self.get_domain_info(domain)
        if not domain_info:
            return 'MEDIUM', 'Unknown domain'
        
        full_domain = domain_info['full_domain']
        suffix = domain_info['suffix']
        
        # Check critical domains
        for critical in CRITICAL_DOMAINS:
            if critical.startswith('.'):
                # Check suffix (like .edu, .gov)
                if suffix == critical[1:]:
                    return 'CRITICAL', f'Critical domain: .{suffix}'
            elif critical in domain or critical == full_domain:
                return 'CRITICAL', f'Critical domain: {critical}'
        
        # Check high priority domains
        for high in HIGH_PRIORITY_DOMAINS:
            if high in domain or high == full_domain:
                return 'HIGH', f'Important service: {high}'
        
        return None, None
    
    def classify_by_subject(self, subject):
        """Classify email based on subject line"""
        if not subject:
            return None, None
        
        subject_lower = subject.lower()
        
        # Check for spam indicators
        for spam_word in SPAM_INDICATORS:
            if spam_word.lower() in subject_lower:
                return 'SPAM', f'Spam indicator: {spam_word}'
        
        # Check for medium priority keywords (signups, accounts, etc.)
        for keyword in MEDIUM_PRIORITY_KEYWORDS:
            if keyword.lower() in subject_lower:
                return 'MEDIUM', f'Account-related: {keyword}'
        
        # Check for low priority keywords (newsletters, promotions)
        for keyword in LOW_PRIORITY_KEYWORDS:
            if keyword.lower() in subject_lower:
                return 'LOW', f'Newsletter/Promotion: {keyword}'
        
        return None, None
    
    def classify_email(self, sender_email, subject, snippet=''):
        """
        Classify email and return priority level and reasoning
        
        Returns:
            tuple: (priority_level, reason, priority_score)
        """
        # First check domain (higher precedence)
        domain_priority, domain_reason = self.classify_by_domain(sender_email)
        
        if domain_priority in ['CRITICAL', 'HIGH']:
            return domain_priority, domain_reason, self.priority_levels[domain_priority]
        
        # Then check subject
        subject_priority, subject_reason = self.classify_by_subject(subject)
        
        # Check snippet for spam indicators
        snippet_lower = snippet.lower() if snippet else ''
        for spam_word in SPAM_INDICATORS:
            if spam_word.lower() in snippet_lower:
                return 'SPAM', f'Spam content detected: {spam_word}', self.priority_levels['SPAM']
        
        # Determine final priority
        if subject_priority:
            return subject_priority, subject_reason, self.priority_levels[subject_priority]
        
        if domain_priority:
            return domain_priority, domain_reason, self.priority_levels[domain_priority]
        
        # Default to MEDIUM if no specific classification
        domain = self.extract_email_domain(sender_email)
        return 'MEDIUM', f'Business email: {domain}', self.priority_levels['MEDIUM']
    
    def get_priority_score(self, priority_level):
        """Get numeric score for priority level"""
        return self.priority_levels.get(priority_level, 0)
