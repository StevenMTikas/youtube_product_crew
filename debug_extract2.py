import re

markdown = "1. First prompt text\n2. Second prompt text\n3. Third prompt text"
prompts = []
lines = markdown.split("\n")
current_prompt = []
in_prompt = False

for line in lines:
    line_stripped = line.strip()
    
    # Skip empty lines when not in a prompt
    if not line_stripped:
        if in_prompt and current_prompt:
            continue
        else:
            continue

    # Check if this is a prompt header
    if re.match(r"^(#{1,3}\s*)?(Prompt\s+)?\d+[.:]?\s*", line_stripped, re.IGNORECASE):
        print(f"Line '{line_stripped}' matches regex")
        print(f"  current_prompt before: {current_prompt}")
        # Save previous prompt if exists
        if current_prompt:
            prompt_text = " ".join(current_prompt).strip()
            print(f"  Saving prompt: {prompt_text} (len={len(prompt_text)})")
            if len(prompt_text) > 20:
                prompts.append(prompt_text)
            current_prompt = []

        # Start new prompt, remove the number/header
        cleaned = re.sub(r"^(#{1,3}\s*)?(Prompt\s+)?\d+[.:]?\s*", "", line_stripped, flags=re.IGNORECASE)
        print(f"  cleaned: {cleaned}")
        if cleaned:
            current_prompt.append(cleaned)
        in_prompt = True
        print(f"  current_prompt after: {current_prompt}")

    elif in_prompt and line_stripped:
        print(f"Line '{line_stripped}' continues prompt")
        current_prompt.append(line_stripped)

# Add last prompt
if current_prompt:
    prompt_text = " ".join(current_prompt).strip()
    print(f"Final prompt: {prompt_text} (len={len(prompt_text)})")
    if len(prompt_text) > 20:
        prompts.append(prompt_text)

print(f"\nFinal prompts: {prompts}")
print(f"Length: {len(prompts)}")

