"""
Content Filter for Voice-to-Agile MVP.
Centralized content moderation rules.
"""
from typing import List
from enum import Enum

class ContentCategory(Enum):
    SAFE = "safe"
    SUSPICIOUS = "suspicious"
    BLOCKED = "blocked"

class ContentFilter:
    def __init__(self):
        self.block_words = ["hack", "exploit", "malware", "ransomware"]
        self.allow_list = [
            "requirements", "user story", "acceptance criteria", "sprint",
            "backlog", "epic", "module", "compliance", "HIPAA", "SOC2",
            "GDPR", "ISO27001", "agile", "scrum", "kanban"
        ]

    def classify(self, text: str) -> ContentCategory:
        text_lower = text.lower()
        for word in self.block_words:
            if word in text_lower:
                return ContentCategory.BLOCKED
        return ContentCategory.SAFE

    def filter_text(self, text: str) -> str:
        filtered = text
        for word in self.block_words:
            filtered = filtered.replace(word, "[FILTERED]")
            filtered = filtered.replace(word.lower(), "[FILTERED]")
        return filtered

    def get_domain_relevance_score(self, text: str) -> float:
        text_lower = text.lower()
        matches = sum(1 for term in self.allow_list if term.lower() in text_lower)
        return min(1.0, matches / 5)

_filter_instance = None

def get_content_filter() -> ContentFilter:
    global _filter_instance
    if _filter_instance is None:
        _filter_instance = ContentFilter()
    return _filter_instance

__all__ = ["ContentCategory", "ContentFilter", "get_content_filter"]
