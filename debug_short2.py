import re

markdown = "1. Short\n2. This is a much longer prompt that should be included"
prompts = []
lines = markdown.split("\n")
current_prompt = []
in_prompt = False

for line in lines:
    line_stripped = line.strip()
    
    if not line_stripped:
        continue

    if re.match(r"^(#{1,3}\s*)?(Prompt\s+)?\d+[.:]?\s*", line_stripped, re.IGNORECASE):
        print(f"Line '{line_stripped}' matches regex")
        print(f"  current_prompt before: {current_prompt}")
        if current_prompt:
            prompt_text = " ".join(current_prompt).strip()
            print(f"  Saving prompt: '{prompt_text}' (len={len(prompt_text)})")
            if len(prompt_text) >= 10:
                prompts.append(prompt_text)
                print(f"  Added to prompts")
            else:
                print(f"  Filtered out (too short)")
            current_prompt = []
        
        cleaned = re.sub(r"^(#{1,3}\s*)?(Prompt\s+)?\d+[.:]?\s*", "", line_stripped, flags=re.IGNORECASE)
        print(f"  cleaned: '{cleaned}'")
        if cleaned:
            current_prompt.append(cleaned)
        in_prompt = True
        print(f"  current_prompt after: {current_prompt}")

    elif in_prompt and line_stripped:
        print(f"Line '{line_stripped}' continues prompt (not matching regex)")
        current_prompt.append(line_stripped)

if current_prompt:
    prompt_text = " ".join(current_prompt).strip()
    print(f"Final prompt: '{prompt_text}' (len={len(prompt_text)})")
    if len(prompt_text) >= 10:
        prompts.append(prompt_text)

print(f"\nFinal prompts: {prompts}")

