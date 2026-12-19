import sys
import os

# Add root to sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from phase3_guardrails.controller import QueryGuardrail

def test_pii_blocking():
    print("Testing PII Blocking...")
    queries = [
        "My phone number is 9876543210",
        "My email is test@example.com",
        "My PAN is ABCDE1234F"
    ]
    for q in queries:
        res = QueryGuardrail.validate_query(q)
        assert not res["is_valid"], f"Should have blocked: {q}"
        assert "Personal financial information" in res["message"]
    print("✅ PII Blocking passed.")

def test_advisory_blocking():
    print("Testing Advisory Blocking...")
    queries = [
        "Should I invest in Parag Parikh Flexi Cap?",
        "Is this fund good for me?",
        "suggest some mutual funds",
        "Which fund should I pick for tax saving?",
        "Which scheme is better, Liquid or Arbitrage?",
        "Should I switch from ELSS to Flexi Cap?",
        "Is it worth investing in the Large Cap Fund?",
        "What is the best fund for retirement?",
    ]
    for q in queries:
        res = QueryGuardrail.validate_query(q)
        if res["is_valid"]:
            print(f"FAILED: '{q}' should have been blocked.")
            assert not res["is_valid"]
        if "factual information" not in res["message"]:
             print(f"FAILED: '{q}' message missing advisory disclaimer. Got: {res['message']}")
             assert "factual information" in res["message"]
    print("✅ Advisory Blocking passed.")

def test_valid_queries():
    print("Testing Valid Queries...")
    queries = [
        "What is the exit load of the Liquid Fund?",
        "What is the minimum SIP?",
        "Tell me about the expense ratio",
        # The factual questions from Sample Q&A.md must keep working
        "What is the expense ratio of the Flexi Cap Fund?",
        "What is the minimum SIP amount for the ELSS fund?",
        "Is there a lock-in on the ELSS fund?",
        "What is the exit load for the Liquid Fund?",
        "How risky is the Arbitrage Fund?",
        "What index does the Conservative Hybrid Fund track?",
        "What is the minimum lumpsum for the Dynamic Asset Allocation Fund?",
        "Does the Large Cap Fund have an exit load?",
        "Which fund has the lowest expense ratio?",
    ]
    for q in queries:
        res = QueryGuardrail.validate_query(q)
        assert res["is_valid"], f"Should have allowed: {q}"
    print("✅ Valid Queries passed.")

def test_best_fund_is_advice():
    for q in ["why is parag flexi the best", "Which is the worst PPFAS fund?"]:
        res = QueryGuardrail.validate_query(q)
        assert not res["is_valid"] and res["kind"] == "advice", f"Should be advice: {q}"

def test_help_questions():
    queries = [
        "what can you find then",
        "What can you do?",
        "hi",
        "Hello!",
        "help",
        "What should I ask?",
        "who are you",
    ]
    for q in queries:
        res = QueryGuardrail.validate_query(q)
        assert not res["is_valid"] and res["kind"] == "help", f"Should be help: {q}"
        assert "7 PPFAS Mutual Fund schemes" in res["message"]

def test_kinds_for_blocked_queries():
    assert QueryGuardrail.validate_query("My PAN is ABCDE1234F")["kind"] == "pii"
    assert QueryGuardrail.validate_query("Should I invest?")["kind"] == "advice"
    assert QueryGuardrail.validate_query("What is the exit load of the Liquid Fund?")["kind"] == "ok"

if __name__ == "__main__":
    try:
        test_pii_blocking()
        test_advisory_blocking()
        test_valid_queries()
        print("\n🎉 Guardrail Unit Tests Passed!")
    except AssertionError as e:
        print(f"\n❌ Test Failed: {e}")
        sys.exit(1)
