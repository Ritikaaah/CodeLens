from api.services.ai_service import generate_ai_review

sample_code = """
def calculate_total(price, quantity):
    result = price * quantity
    return result
"""


sample_findings = [
    {
        "tool": "ruff",
        "issue": "F841",
        "severity": "INFO",
        "line": 3,
        "description": "Local variable is assigned but never used."
    }
]


review = generate_ai_review(sample_code, sample_findings)

print("\n===== CODELENS AI REVIEW =====\n")
print(review)
