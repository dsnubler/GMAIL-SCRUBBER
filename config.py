"""
Configuration for email classification and priority levels
"""

# Priority levels (higher = more important)
PRIORITY_LEVELS = {
    'CRITICAL': 5,      # Government, Education, Financial, Legal
    'HIGH': 4,          # Major services you use (Netflix, etc.)
    'MEDIUM': 3,        # Business emails, Work-related
    'LOW': 2,           # Newsletters, Promotions
    'SPAM': 1           # Likely spam or unwanted
}

# Domain classification rules
CRITICAL_DOMAINS = {
    # Government
    '.gov', '.mil',
    # Education
    '.edu', '.ac.uk', '.edu.au',
    # Financial institutions
    'irs.gov', 'treasury.gov',
    'bankofamerica.com', 'chase.com', 'wellsfargo.com', 'capitalone.com',
    'paypal.com', 'venmo.com', 'stripe.com',
    # Legal
    '.legal', 'court.gov',
    # Healthcare
    'healthcare.gov', 'medicare.gov',
}

HIGH_PRIORITY_DOMAINS = {
    # Major services and subscriptions
    'netflix.com', 'spotify.com', 'amazon.com', 'apple.com',
    'google.com', 'microsoft.com', 'adobe.com',
    'dropbox.com', 'github.com', 'gitlab.com',
    # Utilities
    'att.com', 'verizon.com', 't-mobile.com',
    'pg-e.com', 'utility', 'electric', 'water',
    # Insurance
    'insurance', 'geico.com', 'progressive.com', 'statefarm.com',
    # Travel
    'airlines', 'expedia.com', 'booking.com', 'airbnb.com',
}

MEDIUM_PRIORITY_KEYWORDS = [
    'account', 'signup', 'verification', 'confirm', 'activate',
    'password', 'security', 'invoice', 'receipt', 'order',
    'shipping', 'delivery', 'notification', 'alert'
]

LOW_PRIORITY_KEYWORDS = [
    'newsletter', 'unsubscribe', 'promotion', 'deal', 'offer',
    'sale', 'discount', 'marketing', 'advertisement'
]

SPAM_INDICATORS = [
    'viagra', 'cialis', 'pills', 'lottery', 'winner',
    'claim your prize', 'click here now', 'act now',
    'limited time', 'urgent', 'congratulations you',
    'nigerian prince', 'inheritance', 'million dollars'
]

# Gmail API settings
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly',
          'https://www.googleapis.com/auth/gmail.modify']

# Number of emails to fetch in batches
BATCH_SIZE = 100

# Output settings
OUTPUT_DIR = 'output'
CSV_FILENAME = 'gmail_scrubbed_data.csv'
