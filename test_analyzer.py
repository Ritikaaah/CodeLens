from api.analyzers.static_analyzer import analyze_file

result = analyze_file("api/analyzers/sample.py")

print("\n===== CODELENS REVIEW REPORT =====")

print("File:", result["filename"])
print("Total issues:", result["total_issues"])

for finding in result["findings"]:
    print("\nTool:", finding["tool"])
    print("Issue:", finding["issue"])
    print("Severity:", finding["severity"])
    print("Line:", finding["line"])
    print("Description:", finding["description"])
