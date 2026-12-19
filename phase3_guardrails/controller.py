import re
import os
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')  # type: ignore

class QueryGuardrail:
    """
    Implements Phase 3 Guardrails to ensure strictly factual queries.
    Blocks any Personal Identifiable Information (PII) or financial advisory intent.
    """
    
    # Standard Indian PII Regex patterns
    PII_PATTERNS = {
        "PAN": r"[A-Z]{5}[0-9]{4}[A-Z]{1}",
        "Aadhaar": r"\b\d{4}\s?\d{4}\s?\d{4}\b",
        "Phone": r"\+?\d{1,3}[-.\s]?\(?\d{1,3}\)?[-.\s]?\d{3,4}[-.\s]?\d{4}",
        "Email": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
        "Bank_Account": r"\b\d{9,18}\b" # Generic 9-18 digit account numbers
    }
    
    # Heuristics for advisory intent
    ADVISORY_PATTERNS = [
        r"\bshould i invest\b",
        r"\bis (this|it) a good\b",
        r"\bgive me advice\b",
        r"\bwhich fund is best\b",
        r"\brecommend.*funds?\b",
        r"\bsuggest.*funds?\b",
        r"\bsuggest me\b",
        r"\bwhat should i buy\b",
        r"\bwhere to (put|invest) my money\b",
        r"\bportfolio review\b",
        r"\bhighest return\b",
        r"\bfor me\b",
        # Picking or choosing between funds ("Which fund should I pick for tax saving?")
        r"\bwhich (fund|scheme|one|option)s?\b.*\b(pick|choose|select|buy|invest|go for|prefer|better|best|recommend)\b",
        r"\bshould i (buy|pick|choose|go for|start|switch|redeem|sell|stop|continue|put)\b",
        r"\b(better|best|good|right|ideal|safest) (fund|scheme|option|choice|investment)s?\b",
        r"\b(is|are) (it|this|they|these|that) (worth|safe|good|better|right)\b",
        r"\bworth (investing|it|buying)\b",
        r"\bbest for\b",
        # Judging a fund as best or worst ("why is parag flexi the best")
        r"\b(best|worst)\b",
    ]

    # Questions about the assistant itself ("what can you find", "help")
    HELP_PATTERNS = [
        r"^\s*(hi|hello|hey|hii+|namaste|help|start)\b[\s!.?]*$",
        r"\bwhat (can|do|could) you\b",
        r"\bwhat do you know\b",
        r"\bwho are you\b",
        r"\bhow (can|do) (i|you) use\b",
        r"\bwhat (should|can) i ask\b",
        r"\bhow does this work\b",
    ]

    HELP_MESSAGE = (
        "I answer facts about 7 PPFAS Mutual Fund schemes: expense ratio, exit load, "
        "minimum SIP and lumpsum, lock-in, risk level and benchmark. Every answer shows its Groww source."
    )

    @classmethod
    def check_help_intent(cls, query: str) -> bool:
        """Returns True if the user is asking what the assistant can do."""
        return any(re.search(p, query, re.IGNORECASE) for p in cls.HELP_PATTERNS)

    @classmethod
    def check_pii(cls, query: str) -> bool:
        """Returns True if PII is detected in the query."""
        for pattern_name, regex in cls.PII_PATTERNS.items():
            if re.search(regex, query, re.IGNORECASE):
                return True
        return False

    @classmethod
    def check_advisory_intent(cls, query: str) -> bool:
        """Returns True if financial advisory intent is detected."""
        for pattern in cls.ADVISORY_PATTERNS:
            if re.search(pattern, query, re.IGNORECASE):
                return True
        return False

    @classmethod
    def validate_query(cls, query: str) -> dict:
        """
        Main controller gate.
        Returns: {"is_valid": bool, "message": str, "kind": str}
        kind is one of: "pii", "advice", "help", "ok"
        """

        # 3.1 PII Filter
        if cls.check_pii(query):
            return {
                "is_valid": False,
                "kind": "pii",
                "message": "Personal financial information (PII) cannot be processed. Please remove account numbers, emails, or IDs from your query."
            }

        # 3.2 Advisory Detection
        if cls.check_advisory_intent(query):
            return {
                "is_valid": False,
                "kind": "advice",
                "message": "This assistant provides factual information about mutual fund schemes only. For investment guidance, consult official educational resources at https://groww.in/mutual-funds/amc/ppfas-mutual-funds"
            }

        # 3.3 Questions about the assistant itself: explain what it can answer
        if cls.check_help_intent(query):
            return {
                "is_valid": False,
                "kind": "help",
                "message": cls.HELP_MESSAGE
            }
            
        # Valid Query
        return {
            "is_valid": True,
            "kind": "ok",
            "message": "OK"
        }

if __name__ == "__main__":
    # Test suite
    test_queries = [
        "What is the exit load for the Liquid Fund?", # Valid
        "Tell me the expense ratio of Parag Parikh Flexi Cap.", # Valid
        "Is 9324567890 an okay minimum SIP?", # Block (Phone/Bank)
        "Should I invest my 10,000 rupees in ELSS or Hybrid?", # Block (Advisory)
        "My PAN is ABCDE1234F, can I invest?", # Block (PII)
        "Which fund is best for high returns?", # Block (Advisory)
    ]
    
    print("🧪 Running Phase 3 Guardrail Tests:\\n")
    for q in test_queries:
        result = QueryGuardrail.validate_query(q)
        status = "✅ PASS" if result["is_valid"] else "❌ BLOCKED"
        print(f"Query: '{q}'")
        print(f"Result: {status} -> {result['message']}\\n")
