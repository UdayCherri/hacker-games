import re
import html
from flask import request, abort
from urllib.parse import urlparse

class SecurityUtils:
    """Security utilities for input validation and sanitization"""
    
    @staticmethod
    def sanitize_html(text):
        """Sanitize HTML content to prevent XSS"""
        if not text:
            return ""
        
        # HTML escape the text
        sanitized = html.escape(text)
        
        # Allow basic markdown-style formatting
        sanitized = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', sanitized)
        sanitized = re.sub(r'\*(.*?)\*', r'<em>\1</em>', sanitized)
        sanitized = re.sub(r'`(.*?)`', r'<code>\1</code>', sanitized)
        
        return sanitized
    
    @staticmethod
    def validate_flag_format(flag):
        """Validate flag format THT{...}"""
        if not flag:
            return False
        
        # Check basic format
        pattern = r'^THT\{[a-zA-Z0-9_!@#$%^&*()+=\-\[\]{}|\\:";\'<>?,./~`\s]+\}$'
        return bool(re.match(pattern, flag))
    
    @staticmethod
    def sanitize_filename(filename):
        """Sanitize uploaded filename"""
        if not filename:
            return ""
        
        # Remove directory traversal attempts
        filename = filename.replace('..', '')
        filename = filename.replace('/', '')
        filename = filename.replace('\\', '')
        
        # Keep only alphanumeric, dots, hyphens, underscores
        filename = re.sub(r'[^a-zA-Z0-9._-]', '', filename)
        
        # Limit length
        if len(filename) > 255:
            filename = filename[:255]
        
        return filename
    
    @staticmethod
    def validate_username(username):
        """Validate username format"""
        if not username:
            return False
        
        # Allow alphanumeric, underscore, hyphen
        pattern = r'^[a-zA-Z0-9_-]{3,80}$'
        return bool(re.match(pattern, username))
    
    @staticmethod
    def check_rate_limit(ip_address, max_requests=10, window_minutes=5):
        """Basic rate limiting (should use Redis in production)"""
        # This is a simplified version - in production, use Redis with proper expiration
        return True  # For now, allow all requests
    
    @staticmethod
    def validate_file_upload(file):
        """Validate uploaded file"""
        if not file or not file.filename:
            return False, "No file provided"
        
        # Check file size (handled by Flask config MAX_CONTENT_LENGTH)
        
        # Check file extension
        allowed_extensions = {
            'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 
            'zip', 'tar', 'gz', 'bz2', '7z', 'rar'
        }
        
        filename = file.filename.lower()
        if '.' not in filename:
            return False, "File must have an extension"
        
        extension = filename.rsplit('.', 1)[1]
        if extension not in allowed_extensions:
            return False, f"File type '{extension}' not allowed"
        
        return True, "Valid file"
    
    @staticmethod
    def is_safe_url(target):
        """Check if URL is safe for redirects"""
        if not target:
            return False
        
        parsed = urlparse(target)
        return not parsed.netloc or parsed.netloc == request.host

def admin_required(f):
    """Decorator to require admin privileges"""
    from functools import wraps
    from flask_login import current_user
    from flask import flash, redirect, url_for
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page.', 'danger')
            return redirect(url_for('auth.login'))
        
        if not current_user.is_admin:
            flash('Admin privileges required.', 'danger')
            return redirect(url_for('main.index'))
        
        return f(*args, **kwargs)
    return decorated_function

def validate_csrf():
    """Additional CSRF validation for sensitive operations"""
    from flask_wtf.csrf import validate_csrf
    from flask import request
    
    try:
        validate_csrf(request.form.get('csrf_token'))
        return True
    except:
        return False