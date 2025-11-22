import re

markdown = "1. Short\n2. This is a much longer prompt that should be included"
lines = markdown.split("\n")
print("Lines:")
for i, line in enumerate(lines):
    line_stripped = line.strip()
    matches = bool(re.match(r"^(#{1,3}\s*)?(Prompt\s+)?\d+[.:]?\s*", line_stripped, re.IGNORECASE))
    print(f"  Line {i}: {repr(line)} -> stripped: {repr(line_stripped)} -> matches: {matches}")

# Now test the actual function
from src.youtube_product_crew.tools import image_generator
prompts = image_generator.extract_prompts_from_markdown(markdown)
print(f"\nPrompts: {prompts}")

