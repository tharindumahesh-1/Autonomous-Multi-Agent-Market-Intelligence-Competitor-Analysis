"""
Utility functions for CompetiScout
Helper functions used across the application
"""

import re
import time
from typing import List, Dict
from datetime import datetime
import hashlib


def generate_session_id() -> str:
    """Generate a unique session ID"""
    timestamp = str(time.time())
    return f"session_{hashlib.md5(timestamp.encode()).hexdigest()[:8]}"


def format_execution_time(seconds: float) -> str:
    """Format execution time in human-readable format"""
    if seconds < 60:
        return f"{seconds:.1f} seconds"
    else:
        minutes = int(seconds // 60)
        remaining_seconds = seconds % 60
        return f"{minutes}m {remaining_seconds:.1f}s"


def clean_url(url: str) -> str:
    """Clean and normalize URLs"""
    # Remove trailing slashes
    url = url.rstrip('/')
    
    # Remove query parameters (optional)
    # url = url.split('?')[0]
    
    return url


def extract_domain(url: str) -> str:
    """Extract domain name from URL"""
    try:
        # Remove protocol
        domain = url.split("//")[-1]
        # Remove path
        domain = domain.split("/")[0]
        # Remove www
        domain = domain.replace("www.", "")
        return domain
    except:
        return url


def truncate_text(text: str, max_length: int = 200, suffix: str = "...") -> str:
    """Truncate text to specified length"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def count_words(text: str) -> int:
    """Count words in text"""
    return len(text.split())


def extract_prices(text: str) -> List[str]:
    """Extract price mentions from text"""
    patterns = [
        r'\$[\d,]+(?:\.\d{2})?',  # $1,234.56
        r'€[\d,]+(?:\.\d{2})?',   # €1,234.56
        r'£[\d,]+(?:\.\d{2})?',   # £1,234.56
        r'[\d,]+(?:\.\d{2})?\s*(?:USD|EUR|GBP)',  # 1234.56 USD
    ]
    
    prices = []
    for pattern in patterns:
        matches = re.findall(pattern, text)
        prices.extend(matches)
    
    return list(set(prices))  # Remove duplicates


def format_timestamp(timestamp: float = None) -> str:
    """Format timestamp to readable date/time"""
    if timestamp is None:
        timestamp = time.time()
    
    dt = datetime.fromtimestamp(timestamp)
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe file system operations"""
    # Remove invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)
    # Replace spaces with underscores
    filename = filename.replace(' ', '_')
    # Limit length
    filename = filename[:100]
    return filename


def calculate_similarity(text1: str, text2: str) -> float:
    """
    Calculate simple text similarity (Jaccard similarity)
    
    Returns:
        Similarity score between 0 and 1
    """
    # Tokenize
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())
    
    # Calculate Jaccard similarity
    intersection = words1.intersection(words2)
    union = words1.union(words2)
    
    if not union:
        return 0.0
    
    return len(intersection) / len(union)


def chunk_list(lst: List, chunk_size: int) -> List[List]:
    """Split a list into chunks of specified size"""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def merge_dicts(*dicts) -> Dict:
    """Merge multiple dictionaries"""
    result = {}
    for d in dicts:
        result.update(d)
    return result


def validate_url(url: str) -> bool:
    """Validate if string is a valid URL"""
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
        r'localhost|'  # localhost
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # or IP
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    
    return url_pattern.match(url) is not None


def format_file_size(bytes_size: int) -> str:
    """Format file size in human-readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.1f} TB"


def create_markdown_table(headers: List[str], rows: List[List[str]]) -> str:
    """Create a markdown table from headers and rows"""
    if not headers or not rows:
        return ""
    
    # Create header
    table = "| " + " | ".join(headers) + " |\n"
    table += "| " + " | ".join(["---"] * len(headers)) + " |\n"
    
    # Create rows
    for row in rows:
        table += "| " + " | ".join(str(cell) for cell in row) + " |\n"
    
    return table


def extract_keywords(text: str, top_n: int = 10) -> List[str]:
    """
    Extract top keywords from text (simple frequency-based)
    
    Args:
        text: Input text
        top_n: Number of top keywords to return
        
    Returns:
        List of keywords
    """
    # Simple tokenization
    words = re.findall(r'\b[a-z]{4,}\b', text.lower())
    
    # Common stop words to filter
    stop_words = {'the', 'is', 'at', 'which', 'on', 'in', 'and', 'or', 'to', 
                  'for', 'with', 'from', 'this', 'that', 'they', 'have', 'has'}
    
    # Filter and count
    words = [w for w in words if w not in stop_words]
    word_freq = {}
    for word in words:
        word_freq[word] = word_freq.get(word, 0) + 1
    
    # Sort by frequency
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    
    return [word for word, freq in sorted_words[:top_n]]


# Example usage
if __name__ == "__main__":
    # Test utilities
    print("Session ID:", generate_session_id())
    print("Execution time:", format_execution_time(125.7))
    print("Domain:", extract_domain("https://www.example.com/page?query=123"))
    print("Prices:", extract_prices("Our plans start at $99.99 or €89 per month"))
    print("Keywords:", extract_keywords("artificial intelligence machine learning deep learning"))
