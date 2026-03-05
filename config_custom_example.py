"""
Custom domain configuration
Copy this file to config_custom.py and customize with your own domains
"""

# Add your personal important domains here
CUSTOM_CRITICAL_DOMAINS = {
    # Your banks
    # 'mybank.com',
    # 'mycreditunion.com',
    
    # Your healthcare providers
    # 'myhealthcare.com',
    # 'mydoctor.com',
    
    # Your insurance
    # 'myinsurance.com',
    
    # Your accountant/tax services
    # 'mytaxpro.com',
}

CUSTOM_HIGH_PRIORITY_DOMAINS = {
    # Your workplace
    # 'mycompany.com',
    # 'work.example.com',
    
    # Services you actually use
    # 'mystreaming.com',
    # 'mygym.com',
    # 'myutility.com',
    
    # Your landlord/property management
    # 'myapartment.com',
    
    # Your internet/phone provider
    # 'myisp.com',
}

# Keywords specific to YOUR important emails
CUSTOM_HIGH_PRIORITY_KEYWORDS = [
    # Your name
    # 'john smith',
    
    # Your projects
    # 'project alpha',
    
    # Important recurring subjects
    # 'weekly report',
    # 'team meeting',
]

# Services you want to mark as low priority
CUSTOM_LOW_PRIORITY_DOMAINS = {
    # Social media notifications you don't care about
    # 'facebook.com',
    # 'twitter.com',
    # 'instagram.com',
    # 'tiktok.com',
    
    # Newsletters you subscribed to but never read
    # 'dailynews.com',
    # 'somesubstack.com',
}

# Additional spam indicators specific to you
CUSTOM_SPAM_KEYWORDS = [
    # Add phrases that appear in YOUR spam
    # 'earn money fast',
    # 'work from home',
]

# Domains you know are spam
CUSTOM_SPAM_DOMAINS = {
    # Add known spam domains
    # 'spammer.com',
}
