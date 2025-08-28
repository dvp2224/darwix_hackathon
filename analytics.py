"""
analytics.py

Analytics and heuristics for Empathetic Code Reviewer.
Calculates principle distribution, positivity score, average lengths, and resource link count.
"""
from typing import List, Dict
from collections import Counter

def compute_principle_distribution(comment_types: List[str]) -> Dict[str, int]:
    """Count occurrences of each principle (e.g., performance, naming)."""
    return dict(Counter(comment_types))

def compute_average_length(texts: List[str]) -> float:
    """Compute average length (in words) of a list of texts."""
    if not texts:
        return 0.0
    return sum(len(t.split()) for t in texts) / len(texts)

def compute_positivity_score(positive_rephrasings: List[str], total_comments: int) -> float:
    """Simple positivity score: ratio of positive rephrasings to total comments."""
    if total_comments == 0:
        return 0.0
    return len([p for p in positive_rephrasings if p.strip()]) / total_comments

def compute_resource_link_count(resource_links: List[List[str]]) -> int:
    """Count total number of resource links used."""
    return sum(len(links) for links in resource_links)

def print_analytics(principle_dist: Dict[str, int], avg_pos_len: float, avg_why_len: float, positivity: float, resource_count: int):
    print("\n--- ANALYTICS ---")
    print(f"Principle distribution: {principle_dist}")
    print(f"Average positive rephrasing length: {avg_pos_len:.1f} words")
    print(f"Average 'why' explanation length: {avg_why_len:.1f} words")
    print(f"Positivity score: {positivity:.2f}")
    print(f"Resource link count: {resource_count}")
    print("------------------\n")
