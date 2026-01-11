"""
Product matching utility - helps identify same products across platforms
"""
import re
from difflib import SequenceMatcher


def clean_product_name(name: str) -> str:
    """Clean product name for comparison"""
    if not name:
        return ""
    
    # Convert to lowercase
    name = name.lower()
    
    # Remove common variations
    name = re.sub(r'\(.*?\)', '', name)  # Remove parentheses content
    name = re.sub(r'\[.*?\]', '', name)  # Remove brackets content
    name = re.sub(r'[-_]', ' ', name)    # Replace dashes/underscores with space
    
    # Remove common words
    remove_words = ['new', 'latest', 'original', 'genuine', 'pack of', 'combo', 
                    'offer', 'sale', 'deal', 'with', 'and', 'the', 'a', 'an']
    words = name.split()
    words = [w for w in words if w not in remove_words]
    
    # Remove extra spaces
    name = ' '.join(words)
    name = re.sub(r'\s+', ' ', name).strip()
    
    return name


def calculate_similarity(name1: str, name2: str) -> float:
    """Calculate similarity between two product names (0-1)"""
    clean1 = clean_product_name(name1)
    clean2 = clean_product_name(name2)
    
    if not clean1 or not clean2:
        return 0.0
    
    # Use SequenceMatcher for fuzzy matching
    return SequenceMatcher(None, clean1, clean2).ratio()


def find_matching_product(new_product_name: str, existing_products: list, threshold: float = 0.7) -> dict:
    """
    Find matching product from existing products
    
    Args:
        new_product_name: Name of the new product
        existing_products: List of existing product dictionaries
        threshold: Minimum similarity score (0-1) to consider a match
    
    Returns:
        Matching product dict or None
    """
    best_match = None
    best_score = 0.0
    
    for product in existing_products:
        score = calculate_similarity(new_product_name, product['product_name'])
        
        if score > best_score and score >= threshold:
            best_score = score
            best_match = product
    
    if best_match:
        return {
            'product': best_match,
            'similarity': best_score
        }
    
    return None


def extract_brand(product_name: str) -> str:
    """Extract brand name from product name"""
    # Common brand patterns
    brands = ['samsung', 'apple', 'oneplus', 'xiaomi', 'realme', 'oppo', 'vivo',
              'boat', 'sony', 'jbl', 'mi', 'redmi', 'nokia', 'motorola', 'asus',
              'hp', 'dell', 'lenovo', 'acer', 'nike', 'adidas', 'puma', 'reebok']
    
    name_lower = product_name.lower()
    
    for brand in brands:
        if brand in name_lower:
            return brand.capitalize()
    
    # Try to get first word as brand
    words = product_name.split()
    if words:
        return words[0].capitalize()
    
    return "Unknown"
