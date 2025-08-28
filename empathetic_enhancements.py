"""
empathetic_enhancements.py

This module provides additional features for the Empathetic Code Reviewer:
- Contextual tone adjustment (severity analysis)
- External resource linking
- Holistic summary generation
- Severity badges and resource aggregation
"""
from enum import Enum
from typing import List, Dict, Tuple
import difflib
def generate_code_diff(original: str, improved: str) -> str:
    """Generate a unified diff between original and improved code as markdown."""
    original_lines = original.strip().splitlines()
    improved_lines = improved.strip().splitlines()
    diff = difflib.unified_diff(
        original_lines, improved_lines,
        fromfile='Original', tofile='Improved', lineterm=''
    )
    diff_text = '\n'.join(diff)
    if not diff_text.strip():
        return '_No changes detected._'
    return f'```diff\n{diff_text}\n```'

def plain_english_summary(comment: str, review_type: str) -> str:
    """Return a plain English summary for accessibility."""
    # Simple mapping for demo; can be expanded or AI-generated
    if review_type == "performance":
        return "This suggestion will help your code run faster and handle more data."
    if review_type == "naming":
        return "This suggestion will make your code easier to read and understand."
    if review_type == "redundancy":
        return "This suggestion will make your code simpler and cleaner."
    if review_type == "style":
        return "This suggestion will make your code look more professional."
    return "This suggestion will help improve your code."

class SeverityLevel(Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"

def analyze_severity(comment: str) -> SeverityLevel:
    """Analyze the severity of a review comment based on keywords."""
    comment_lower = comment.lower()
    if any(word in comment_lower for word in ["inefficient", "wrong", "bad", "never", "always", "must", "redundant", "slow", "critical"]):
        return SeverityLevel.HIGH
    if any(word in comment_lower for word in ["should", "could", "unclear", "confusing", "improve", "better", "not optimal"]):
        return SeverityLevel.MEDIUM
    return SeverityLevel.LOW

def get_severity_badge(severity: SeverityLevel) -> str:
    """Return an emoji badge for the severity level."""
    if severity == SeverityLevel.HIGH:
        return "🚩 (High Severity)"
    if severity == SeverityLevel.MEDIUM:
        return "⚠️ (Medium Severity)"
    return "✅ (Low Severity)"

RESOURCE_LINKS = {
    "performance": [
        ("PEP 8: List Comprehensions", "https://peps.python.org/pep-0008/#list-comprehensions"),
        ("Python Docs: List Comprehensions", "https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions")
    ],
    "naming": [
        ("PEP 8: Naming Conventions", "https://peps.python.org/pep-0008/#naming-conventions"),
        ("Real Python: Naming Styles", "https://realpython.com/python-pep8/#naming-styles")
    ],
    "redundancy": [
        ("Zen of Python", "https://peps.python.org/pep-0020/"),
        ("PEP 8: Programming Recommendations", "https://peps.python.org/pep-0008/#programming-recommendations")
    ],
    "style": [
        ("PEP 8: Style Guide", "https://peps.python.org/pep-0008/"),
    ],
    "general": [
        ("Python Docs", "https://docs.python.org/3/"),
    ]
}

def get_resource_links(review_type: str) -> List[Tuple[str, str]]:
    """Return a list of (title, url) tuples for the given review type."""
    return RESOURCE_LINKS.get(review_type.lower(), RESOURCE_LINKS["general"])

def format_resource_links(links: List[Tuple[str, str]]) -> str:
    """Format resource links as markdown list."""
    return "\n".join([f"- [{title}]({url})" for title, url in links])

def generate_holistic_summary(comment_types: List[str]) -> str:
    """Generate a holistic summary based on the types of comments."""
    if not comment_types:
        return "Great job! No major issues were found. Keep up the good work!"
    summary = "Overall, your code demonstrates a solid foundation. "
    if "performance" in comment_types:
        summary += "You've shown an ability to solve the problem, and with a few optimizations, your code can scale even better. "
    if "naming" in comment_types:
        summary += "Improving variable names will make your code even more readable and maintainable. "
    if "redundancy" in comment_types:
        summary += "Adopting more idiomatic Python will help you write cleaner, more concise code. "
    if "style" in comment_types:
        summary += "Following style guidelines will make your code more professional. "
    summary += "Your willingness to seek feedback and improve is commendable. Keep coding with curiosity and confidence!"
    return summary

def aggregate_resource_links(all_types: List[str]) -> List[Tuple[str, str]]:
    """Aggregate all unique resource links for the report footer."""
    seen = set()
    links = []
    for t in all_types:
        for title, url in get_resource_links(t):
            if url not in seen:
                seen.add(url)
                links.append((title, url))
    return links
