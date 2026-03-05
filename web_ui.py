"""
Web UI for viewing and managing classified emails
"""
import os
import sys
import pandas as pd
from flask import Flask, render_template, request, jsonify, send_from_directory
from datetime import datetime


app = Flask(__name__)

# Global variable to store email data
emails_df = None
csv_file_path = None


@app.route('/')
def index():
    """Main page showing email dashboard"""
    if emails_df is None:
        return "No data loaded. Please run the scrubber first.", 404
    
    # Get summary statistics
    total_emails = len(emails_df)
    priority_counts = emails_df['priority'].value_counts().to_dict()
    unread_count = int(emails_df['is_unread'].sum())
    
    # Get filter parameters
    priority_filter = request.args.get('priority', 'ALL')
    domain_filter = request.args.get('domain', '')
    unread_only = request.args.get('unread', 'false') == 'true'
    
    # Apply filters
    filtered_df = emails_df.copy()
    
    if priority_filter != 'ALL':
        filtered_df = filtered_df[filtered_df['priority'] == priority_filter]
    
    if domain_filter:
        filtered_df = filtered_df[filtered_df['sender_domain'].str.contains(domain_filter, case=False, na=False)]
    
    if unread_only:
        filtered_df = filtered_df[filtered_df['is_unread'] == True]
    
    # Get top domains
    top_domains = emails_df['sender_domain'].value_counts().head(20).to_dict()
    
    # Convert to records for template
    emails = filtered_df.to_dict('records')
    
    return render_template('index.html',
                         emails=emails,
                         total_emails=total_emails,
                         filtered_count=len(filtered_df),
                         priority_counts=priority_counts,
                         unread_count=unread_count,
                         top_domains=top_domains,
                         current_filter=priority_filter,
                         domain_filter=domain_filter,
                         unread_only=unread_only)


@app.route('/api/stats')
def get_stats():
    """API endpoint for statistics"""
    if emails_df is None:
        return jsonify({'error': 'No data loaded'}), 404
    
    stats = {
        'total_emails': len(emails_df),
        'priority_breakdown': emails_df['priority'].value_counts().to_dict(),
        'unread_count': int(emails_df['is_unread'].sum()),
        'top_domains': emails_df['sender_domain'].value_counts().head(10).to_dict(),
        'by_priority_unread': emails_df[emails_df['is_unread']].groupby('priority').size().to_dict()
    }
    
    return jsonify(stats)


@app.route('/api/export/<priority>')
def export_priority(priority):
    """Export emails of specific priority to CSV"""
    if emails_df is None:
        return jsonify({'error': 'No data loaded'}), 404
    
    if priority == 'ALL':
        filtered_df = emails_df
    else:
        filtered_df = emails_df[emails_df['priority'] == priority]
    
    filename = f"emails_{priority}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    filepath = os.path.join('output', filename)
    
    filtered_df.to_csv(filepath, index=False)
    
    return send_from_directory('output', filename, as_attachment=True)


@app.route('/api/message_ids/<priority>')
def get_message_ids(priority):
    """Get message IDs for bulk operations"""
    if emails_df is None:
        return jsonify({'error': 'No data loaded'}), 404
    
    if priority == 'ALL':
        filtered_df = emails_df
    else:
        filtered_df = emails_df[emails_df['priority'] == priority]
    
    message_ids = filtered_df['message_id'].tolist()
    
    return jsonify({
        'count': len(message_ids),
        'message_ids': message_ids,
        'priority': priority
    })


def create_html_template():
    """Create HTML template if it doesn't exist"""
    template_dir = 'templates'
    os.makedirs(template_dir, exist_ok=True)
    
    html_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Gmail Scrubber - Email Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #f5f5f5; padding: 20px; }
        .container { max-width: 1400px; margin: 0 auto; }
        h1 { color: #333; margin-bottom: 20px; }
        
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 30px; }
        .stat-card { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .stat-card h3 { font-size: 14px; color: #666; margin-bottom: 10px; text-transform: uppercase; }
        .stat-card .number { font-size: 32px; font-weight: bold; color: #333; }
        .stat-card.critical { border-left: 4px solid #dc3545; }
        .stat-card.high { border-left: 4px solid #fd7e14; }
        .stat-card.medium { border-left: 4px solid #ffc107; }
        .stat-card.low { border-left: 4px solid #17a2b8; }
        .stat-card.spam { border-left: 4px solid #6c757d; }
        
        .filters { background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .filters h3 { margin-bottom: 15px; }
        .filter-group { display: flex; gap: 15px; flex-wrap: wrap; align-items: center; }
        .filter-group label { font-weight: 500; }
        .filter-group select, .filter-group input { padding: 8px 12px; border: 1px solid #ddd; border-radius: 4px; }
        .filter-group button { padding: 8px 20px; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer; }
        .filter-group button:hover { background: #0056b3; }
        
        .email-list { background: white; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .email-item { padding: 15px 20px; border-bottom: 1px solid #e9ecef; display: grid; grid-template-columns: 100px 250px 1fr 150px; gap: 15px; align-items: start; }
        .email-item:last-child { border-bottom: none; }
        .email-item:hover { background: #f8f9fa; }
        .email-item.unread { background: #e7f3ff; font-weight: 500; }
        
        .priority-badge { display: inline-block; padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: 600; text-transform: uppercase; }
        .priority-badge.critical { background: #dc3545; color: white; }
        .priority-badge.high { background: #fd7e14; color: white; }
        .priority-badge.medium { background: #ffc107; color: #333; }
        .priority-badge.low { background: #17a2b8; color: white; }
        .priority-badge.spam { background: #6c757d; color: white; }
        
        .sender { font-size: 14px; color: #333; }
        .domain { font-size: 12px; color: #666; }
        
        .subject { font-size: 14px; color: #333; margin-bottom: 4px; }
        .snippet { font-size: 12px; color: #666; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
        
        .date { font-size: 12px; color: #999; text-align: right; }
        .reason { font-size: 11px; color: #666; font-style: italic; margin-top: 4px; }
        
        .export-section { margin-top: 30px; padding: 20px; background: white; border-radius: 8px; }
        .export-btn { padding: 10px 20px; background: #28a745; color: white; border: none; border-radius: 4px; cursor: pointer; margin-right: 10px; }
        .export-btn:hover { background: #218838; }
        
        .no-results { padding: 40px; text-align: center; color: #999; }
    </style>
</head>
<body>
    <div class="container">
        <h1>📧 Gmail Scrubber Dashboard</h1>
        
        <div class="stats">
            <div class="stat-card">
                <h3>Total Emails</h3>
                <div class="number">{{ total_emails }}</div>
            </div>
            <div class="stat-card critical">
                <h3>Critical</h3>
                <div class="number">{{ priority_counts.get('CRITICAL', 0) }}</div>
            </div>
            <div class="stat-card high">
                <h3>High Priority</h3>
                <div class="number">{{ priority_counts.get('HIGH', 0) }}</div>
            </div>
            <div class="stat-card medium">
                <h3>Medium</h3>
                <div class="number">{{ priority_counts.get('MEDIUM', 0) }}</div>
            </div>
            <div class="stat-card low">
                <h3>Low Priority</h3>
                <div class="number">{{ priority_counts.get('LOW', 0) }}</div>
            </div>
            <div class="stat-card spam">
                <h3>Spam</h3>
                <div class="number">{{ priority_counts.get('SPAM', 0) }}</div>
            </div>
        </div>
        
        <div class="filters">
            <h3>Filters</h3>
            <form method="GET" class="filter-group">
                <label>Priority:</label>
                <select name="priority">
                    <option value="ALL" {% if current_filter == 'ALL' %}selected{% endif %}>All</option>
                    <option value="CRITICAL" {% if current_filter == 'CRITICAL' %}selected{% endif %}>Critical</option>
                    <option value="HIGH" {% if current_filter == 'HIGH' %}selected{% endif %}>High</option>
                    <option value="MEDIUM" {% if current_filter == 'MEDIUM' %}selected{% endif %}>Medium</option>
                    <option value="LOW" {% if current_filter == 'LOW' %}selected{% endif %}>Low</option>
                    <option value="SPAM" {% if current_filter == 'SPAM' %}selected{% endif %}>Spam</option>
                </select>
                
                <label>Domain:</label>
                <input type="text" name="domain" placeholder="Filter by domain..." value="{{ domain_filter }}">
                
                <label>
                    <input type="checkbox" name="unread" value="true" {% if unread_only %}checked{% endif %}>
                    Unread only
                </label>
                
                <button type="submit">Apply Filters</button>
            </form>
        </div>
        
        <div class="email-list">
            <div style="padding: 15px 20px; background: #f8f9fa; font-weight: 600; display: grid; grid-template-columns: 100px 250px 1fr 150px; gap: 15px;">
                <div>Priority</div>
                <div>From</div>
                <div>Subject</div>
                <div>Date</div>
            </div>
            
            {% if emails %}
                {% for email in emails %}
                <div class="email-item {% if email.is_unread %}unread{% endif %}">
                    <div>
                        <span class="priority-badge {{ email.priority.lower() }}">{{ email.priority }}</span>
                    </div>
                    <div>
                        <div class="sender">{{ email.sender[:40] }}{% if email.sender|length > 40 %}...{% endif %}</div>
                        <div class="domain">{{ email.sender_domain }}</div>
                    </div>
                    <div>
                        <div class="subject">{{ email.subject }}</div>
                        <div class="snippet">{{ email.snippet }}</div>
                        <div class="reason">{{ email.classification_reason }}</div>
                    </div>
                    <div class="date">{{ email.date }}</div>
                </div>
                {% endfor %}
            {% else %}
                <div class="no-results">No emails match the current filters</div>
            {% endif %}
        </div>
        
        <div class="export-section">
            <h3 style="margin-bottom: 15px;">Export Options</h3>
            <p style="margin-bottom: 15px; color: #666;">Showing {{ filtered_count }} of {{ total_emails }} emails</p>
            <a href="/api/export/ALL"><button class="export-btn">Export All (CSV)</button></a>
            <a href="/api/export/CRITICAL"><button class="export-btn">Export Critical</button></a>
            <a href="/api/export/HIGH"><button class="export-btn">Export High Priority</button></a>
            <a href="/api/export/SPAM"><button class="export-btn">Export Spam</button></a>
            <a href="/api/message_ids/{{ current_filter }}" target="_blank"><button class="export-btn" style="background: #6c757d;">Get Message IDs (JSON)</button></a>
        </div>
    </div>
</body>
</html>'''
    
    with open(os.path.join(template_dir, 'index.html'), 'w') as f:
        f.write(html_content)


def load_csv(csv_path):
    """Load CSV file into DataFrame"""
    global emails_df, csv_file_path
    
    if not os.path.exists(csv_path):
        print(f"Error: CSV file not found: {csv_path}")
        return False
    
    try:
        emails_df = pd.read_csv(csv_path)
        csv_file_path = csv_path
        print(f"✓ Loaded {len(emails_df)} emails from {csv_path}")
        return True
    except Exception as e:
        print(f"Error loading CSV: {e}")
        return False


def main():
    if len(sys.argv) < 2:
        print("Usage: python web_ui.py <csv_file_path>")
        print("\nOr run the scrubber first:")
        print("  python main.py")
        return 1
    
    csv_path = sys.argv[1]
    
    # Create HTML template
    create_html_template()
    
    # Load CSV
    if not load_csv(csv_path):
        return 1
    
    print("\n" + "="*60)
    print("Starting Gmail Scrubber Web UI...")
    print("="*60)
    print("\nOpen your browser to: http://localhost:5000")
    print("Press Ctrl+C to stop the server\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
