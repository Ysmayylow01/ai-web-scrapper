"""
Utility functions for the web scraper
"""

def clean_with_ai(text):
    """
    Clean and format text using AI (placeholder implementation)
    In production, this could use an AI API to clean/summarize text
    
    For now, it just does basic cleaning:
    - Remove extra whitespace
    - Remove special characters
    - Trim to reasonable length
    """
    if not text:
        return ""
    
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    # Remove excessive punctuation
    text = text.replace('...', '.')
    text = text.replace('!!', '!')
    text = text.replace('??', '?')
    
    # Trim if too long
    max_length = 500
    if len(text) > max_length:
        text = text[:max_length] + '...'
    
    return text.strip()


def summarize_text(text, max_length=200):
    """
    Summarize text to a specific length
    This is a simple implementation - could be enhanced with AI
    """
    if not text or len(text) <= max_length:
        return text
    
    # Split into sentences
    sentences = text.split('.')
    
    summary = ""
    for sentence in sentences:
        if len(summary) + len(sentence) <= max_length:
            summary += sentence + '.'
        else:
            break
    
    return summary.strip() or text[:max_length] + '...'


def extract_keywords(text, max_keywords=5):
    """
    Extract keywords from text
    Simple implementation - could be enhanced with NLP
    """
    if not text:
        return []
    
    # Remove common words
    common_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'up', 'about', 'into', 'through', 'during',
        'including', 'until', 'against', 'among', 'throughout', 'despite',
        'towards', 'upon', 'concerning', 'is', 'are', 'was', 'were', 'be',
        'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
        'would', 'should', 'could', 'may', 'might', 'must', 'can', 'this',
        'that', 'these', 'those'
    }
    
    # Split and clean words
    words = text.lower().split()
    words = [w.strip('.,!?;:()[]{}') for w in words]
    
    # Filter and count
    word_freq = {}
    for word in words:
        if len(word) > 3 and word not in common_words:
            word_freq[word] = word_freq.get(word, 0) + 1
    
    # Sort by frequency
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    
    # Return top keywords
    return [word for word, freq in sorted_words[:max_keywords]]