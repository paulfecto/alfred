"""
Shared pattern matching utilities.
Provides common functions for keyword matching across category and exclusion detection.
"""

from typing import Optional


def match_keywords(
    text: str,
    patterns: dict[str, list[str]],
    use_longest_match: bool = True,
) -> Optional[str]:
    """
    Match text against a dictionary of keyword patterns.

    Args:
        text: Text to search in (will be lowercased)
        patterns: Dictionary mapping category names to lists of keywords
        use_longest_match: If True, prefer matches with longer keywords
                          to avoid order-dependent issues

    Returns:
        Matched category name, or None if no match

    Example:
        >>> patterns = {"saas": ["GitHub", "AWS"], "shopping": ["Amazon"]}
        >>> match_keywords("GitHub AWS payment", patterns)
        'saas'
    """
    text = text.lower()
    matches: list[tuple[str, str]] = []

    for category, keywords in patterns.items():
        for keyword in keywords:
            if keyword.lower() in text:
                matches.append((keyword, category))

    if not matches:
        return None

    if use_longest_match:
        # Sort by keyword length descending, then return the category of longest match
        matches.sort(key=lambda x: len(x[0]), reverse=True)

    return matches[0][1]


def find_all_matches(
    text: str,
    patterns: dict[str, list[str]],
) -> list[tuple[str, str]]:
    """
    Find all matching keywords in text.

    Args:
        text: Text to search in (will be lowercased)
        patterns: Dictionary mapping category names to lists of keywords

    Returns:
        List of (keyword, category) tuples for all matches,
        sorted by keyword length descending
    """
    text = text.lower()
    matches: list[tuple[str, str]] = []

    for category, keywords in patterns.items():
        for keyword in keywords:
            if keyword.lower() in text:
                matches.append((keyword, category))

    # Sort by keyword length descending
    matches.sort(key=lambda x: len(x[0]), reverse=True)
    return matches
