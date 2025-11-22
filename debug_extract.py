import re
markdown = "1. First prompt text\n2. Second prompt text\n3. Third prompt text"
lines = markdown.split("\n")
print("Lines:")
for i, line in enumerate(lines):
    line_stripped = line.strip()
    matches = bool(re.match(r"^(#{1,3}\s*)?(Prompt\s+)?\d+[.:]?\s*", line_stripped, re.IGNORECASE))
    print(f"  Line {i}: {repr(line)} -> stripped: {repr(line_stripped)} -> matches: {matches}")

