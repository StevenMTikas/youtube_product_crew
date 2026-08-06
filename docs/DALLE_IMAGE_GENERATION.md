# DALL-E Image Generation Feature

## Overview

The YouTube Product Crew now automatically generates product images using OpenAI's DALL-E API! When you run the crew, it will:

1. Create 8 detailed image prompts optimized for DALL-E
2. Automatically generate images using DALL-E 3
3. Save all images to `output/images/` directory
4. Name images as `{product_name}_1.png`, `{product_name}_2.png`, etc.

## How It Works

### Workflow

```
1. Research Agents → Gather product information
2. Script Writer → Create YouTube script
3. Image Prompt Generator → Create 8 DALL-E prompts
4. Image Generator → Generate images using DALL-E
5. SEO Specialist → Create keywords, title, description
```

### Image Categories

The system generates 8 different types of product images:

1. **Main Product Shot** - Clean background, professional
2. **Lifestyle/Usage Shot** - Product in use
3. **Close-up Detail Shot** - Highlighting features
4. **Different Angle/Perspective** - Alternative view
5. **Feature Highlight Shot** - Specific feature focus
6. **Professional Studio Setup** - High-end photography style
7. **Environmental/Context Shot** - Product in environment
8. **Creative/Artistic Shot** - Unique perspective

## Setup Requirements

### 1. Install Dependencies

The required packages are already in `pyproject.toml`:

```bash
# Install/update dependencies
uv sync
```

Dependencies added:
- `openai>=1.0.0` - OpenAI API client
- `requests>=2.31.0` - For downloading images

### 2. Set OpenAI API Key

You need an OpenAI API key with access to DALL-E 3:

**Windows:**
```bash
setx OPENAI_API_KEY "your-api-key-here"
```

**Linux/Mac:**
```bash
export OPENAI_API_KEY="your-api-key-here"
```

Or add to your `.env` file:
```
OPENAI_API_KEY=your-api-key-here
```

### 3. Get an OpenAI API Key

1. Go to https://platform.openai.com/api-keys
2. Create a new API key
3. Make sure you have credits in your account
4. DALL-E 3 pricing: ~$0.04 per image (standard quality, 1024x1024)

## Usage

### Running the Crew

Simply run the crew as normal:

```bash
uv run youtube_product_crew
```

Or with a specific product:

```bash
# Via GUI
uv run gui
# Then use "Run Product Crew & Add Affiliate Link"
```

### Output Files

The images themselves always end up in `output/images/`, but whether the markdown
report/prompt files stick around depends on how you ran the crew:

**CLI path** (`uv run youtube_product_crew` / `crewai run`) - leaves the flat files in
place:

```
output/
├── images/                          # Generated images
│   ├── Amazon_Fire_TV_65_1.png
│   ├── Amazon_Fire_TV_65_2.png
│   ├── Amazon_Fire_TV_65_3.png
│   ├── ...
│   └── Amazon_Fire_TV_65_8.png
├── image_prompts.md                 # The prompts used
├── image_generation_report.md       # Generation report
├── script.md
├── keywords.md
├── title.md
└── description.md
```

**GUI path** (`uv run gui` → "Run Product Crew & Add Affiliate Link") - compiles
`image_prompts.md` and `image_generation_report.md` into
`background/{product_slug}_background.md` (along with the research files), compiles
`script.md`/`keywords.md`/`title.md`/`description.md` into
`output/{product_slug}_deliverable.md`, and deletes the individual source files. Only
the two compiled files and `output/images/` remain. See
[Setup Guide](SETUP_GUIDE.md#output-files) for details.

## Configuration

### DALL-E Settings

You can customize the image generation in `tasks.yaml`:

```yaml
image_generation_task:
  description: >
    ...
    Use the DALL-E Image Generator tool with these parameters:
    - model: dall-e-3          # or dall-e-2
    - size: 1024x1024          # or 1792x1024, 1024x1792
    - quality: standard        # or hd (costs more)
```

### Model Options

**DALL-E 3** (default):
- Higher quality images
- Better prompt understanding
- Sizes: 1024x1024, 1792x1024, 1024x1792
- Quality: standard ($0.04) or hd ($0.08)

**DALL-E 2**:
- Lower cost
- Sizes: 256x256, 512x512, 1024x1024
- Price: $0.016-$0.020 per image

## Cost Estimation

For a typical run generating 8 images:

- **DALL-E 3 (standard)**: 8 × $0.04 = **$0.32**
- **DALL-E 3 (HD)**: 8 × $0.08 = **$0.64**
- **DALL-E 2**: 8 × $0.02 = **$0.16**

## Files Added/Modified

### New Files

1. **`src/youtube_product_crew/tools/image_generator.py`**
   - Core image generation logic
   - Prompt extraction from markdown
   - DALL-E API integration
   - Image downloading and saving

2. **`src/youtube_product_crew/tools/dalle_tool.py`**
   - CrewAI tool wrapper for DALL-E
   - Pydantic input schema
   - Result formatting

### Modified Files

1. **`src/youtube_product_crew/config/agents.yaml`**
   - Updated `image_prompt_generator` agent
   - Added `image_generator` agent

2. **`src/youtube_product_crew/config/tasks.yaml`**
   - Updated `image_prompt_generation_task`
   - Added `image_generation_task`

3. **`src/youtube_product_crew/crew.py`**
   - Added `image_generator()` agent method
   - Added `image_generation_task()` task method
   - Added to crew workflow

4. **`pyproject.toml`**
   - Added `openai>=1.0.0` dependency
   - Added `requests>=2.31.0` dependency

## Troubleshooting

### API Key Issues

**Error:** `openai.AuthenticationError`

**Solution:**
```bash
# Check if API key is set
echo $OPENAI_API_KEY  # Linux/Mac
echo %OPENAI_API_KEY%  # Windows

# Set it if missing
export OPENAI_API_KEY="your-key"  # Linux/Mac
setx OPENAI_API_KEY "your-key"    # Windows
```

### Rate Limits

**Error:** `RateLimitError`

**Solution:**
- DALL-E 3 has rate limits (e.g., 5 images/minute for free tier)
- The tool processes images sequentially to avoid hitting limits
- If you hit limits, wait a minute and the crew will continue

### Insufficient Credits

**Error:** `InsufficientQuotaError`

**Solution:**
- Add credits to your OpenAI account
- Check usage at https://platform.openai.com/usage

### No Prompts Found

**Error:** "No prompts found in the file"

**Solution:**
- Check `output/image_prompts.md` exists
- Ensure prompts are clearly numbered (1-8)
- The prompt extraction is flexible but works best with numbered prompts

## Advanced Usage

### Using the Tool Directly

You can use the image generator independently:

```python
from youtube_product_crew.tools.image_generator import generate_images_from_file

results = generate_images_from_file(
    product_name="My Product",
    prompts_file="output/image_prompts.md",
    output_dir="output/images",
    model="dall-e-3",
    size="1024x1024",
    quality="standard"
)

print(f"Generated {results['images_generated']} images")
```

### Custom Prompts

You can create your own prompts file:

```python
from youtube_product_crew.tools.image_generator import generate_images_from_prompts

prompts = [
    "A professional product photo of a smartphone on a white background",
    "A lifestyle shot of someone using the smartphone",
    # ... more prompts
]

results = generate_images_from_prompts(
    product_name="Smartphone",
    prompts=prompts,
    output_dir="my_images"
)
```

## Benefits

✅ **Automated** - No manual image generation needed
✅ **Professional** - 8 different high-quality product images
✅ **Consistent** - All images follow the same product theme
✅ **Ready to Use** - Images saved with clear filenames
✅ **Cost-Effective** - ~$0.32 for 8 professional images
✅ **Integrated** - Seamlessly part of the crew workflow

## Example Output

After running the crew for "Amazon Fire TV 65 Omni Mini-LED Series":

```
output/images/
├── Amazon_Fire_TV_65_Omni_Mini_LED_Series_1.png  # Main product shot
├── Amazon_Fire_TV_65_Omni_Mini_LED_Series_2.png  # Lifestyle shot
├── Amazon_Fire_TV_65_Omni_Mini_LED_Series_3.png  # Close-up
├── Amazon_Fire_TV_65_Omni_Mini_LED_Series_4.png  # Different angle
├── Amazon_Fire_TV_65_Omni_Mini_LED_Series_5.png  # Feature highlight
├── Amazon_Fire_TV_65_Omni_Mini_LED_Series_6.png  # Studio setup
├── Amazon_Fire_TV_65_Omni_Mini_LED_Series_7.png  # Environmental
└── Amazon_Fire_TV_65_Omni_Mini_LED_Series_8.png  # Creative shot
```

## Next Steps

1. **Install dependencies:** `uv sync`
2. **Set API key:** `export OPENAI_API_KEY="your-key"`
3. **Run the crew:** `uv run youtube_product_crew`
4. **Check images:** Look in `output/images/`
5. **Use in videos:** Import images into your video editor!

---

**Note:** Make sure you have sufficient OpenAI API credits before running. Each full crew run will generate 8 images (~$0.32 with DALL-E 3 standard quality).

