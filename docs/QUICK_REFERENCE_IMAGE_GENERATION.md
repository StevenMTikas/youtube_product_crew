# DALL-E Image Generation - Quick Reference

## 🚀 Quick Start

### 1. Setup (One-time)

```bash
# Install dependencies
uv sync

# Set your OpenAI API key
export OPENAI_API_KEY="your-api-key-here"  # Linux/Mac
setx OPENAI_API_KEY "your-api-key-here"    # Windows
```

### 2. Run

```bash
# Run the crew (includes automatic image generation)
uv run youtube_product_crew
```

### 3. Check Output

```bash
# Images will be in:
output/images/{product_name}_1.png
output/images/{product_name}_2.png
...
output/images/{product_name}_8.png
```

---

## 📊 What You Get

### 8 Professional Product Images

1. **Main Product Shot** - Clean, professional background
2. **Lifestyle Shot** - Product in use
3. **Close-up Detail** - Feature highlights
4. **Different Angle** - Alternative perspective
5. **Feature Highlight** - Specific feature focus
6. **Studio Setup** - High-end photography
7. **Environmental** - Product in context
8. **Creative/Artistic** - Unique perspective

### Output Files

```
output/
├── images/
│   ├── {product_name}_1.png
│   ├── {product_name}_2.png
│   └── ... (8 total)
├── image_prompts.md
├── image_generation_report.md
├── script.md
├── keywords.md
├── title.md
└── description.md
```

**Note:** This flat layout is what you get from the CLI path (`uv run youtube_product_crew`).
If you run via the GUI, the markdown files above are compiled into
`background/{product_slug}_background.md` and `output/{product_slug}_deliverable.md`
and then deleted — only those two files plus `output/images/` remain. See
[Setup Guide](SETUP_GUIDE.md#output-files).

---

## 💰 Cost

| Configuration | Cost per Run |
|--------------|--------------|
| **DALL-E 3 Standard** (default) | **$0.32** |
| DALL-E 3 HD | $0.64 |
| DALL-E 2 | $0.16 |

**8 images × $0.04 each = $0.32** (recommended)

---

## ⚙️ Configuration

### Change Image Settings

Edit `src/youtube_product_crew/config/tasks.yaml`:

```yaml
image_generation_task:
  description: >
    ...
    - model: dall-e-3        # or dall-e-2
    - size: 1024x1024        # or 1792x1024, 1024x1792
    - quality: standard      # or hd
```

### Available Options

**Models:**
- `dall-e-3` (recommended) - Higher quality
- `dall-e-2` - Lower cost

**Sizes (DALL-E 3):**
- `1024x1024` (recommended) - Square
- `1792x1024` - Landscape
- `1024x1792` - Portrait

**Quality (DALL-E 3 only):**
- `standard` (recommended) - $0.04/image
- `hd` - $0.08/image

---

## 🔧 Troubleshooting

### "No module named 'openai'"

```bash
uv sync
```

### "AuthenticationError"

```bash
# Check API key is set
echo $OPENAI_API_KEY  # Linux/Mac
echo %OPENAI_API_KEY%  # Windows

# Set it
export OPENAI_API_KEY="sk-..."  # Linux/Mac
setx OPENAI_API_KEY "sk-..."    # Windows
```

### "RateLimitError"

Wait 1 minute and try again. Free tier has limits.

### "InsufficientQuotaError"

Add credits at https://platform.openai.com/account/billing

### "No prompts found"

Check that `output/image_prompts.md` exists and has numbered prompts (1-8).

---

## 📝 Files Added

### New Files

1. `src/youtube_product_crew/tools/image_generator.py` - Core logic
2. `src/youtube_product_crew/tools/dalle_tool.py` - CrewAI tool
3. `DALLE_IMAGE_GENERATION.md` - Full documentation
4. `IMAGE_GENERATION_SUMMARY.md` - Technical summary

### Modified Files

1. `src/youtube_product_crew/config/agents.yaml` - Added image_generator agent
2. `src/youtube_product_crew/config/tasks.yaml` - Added image_generation_task
3. `src/youtube_product_crew/crew.py` - Integrated into workflow
4. `pyproject.toml` - Added openai and requests dependencies
5. `README.md` - Updated with feature info

---

## 🎯 Usage Examples

### Basic (Automatic)

```bash
# Just run the crew - images are generated automatically!
uv run youtube_product_crew
```

### Via GUI

```bash
uv run gui
# Use "Run Product Crew & Add Affiliate Link" tab
```

### Programmatic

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

print(f"Generated: {results['images_generated']}")
```

---

## ✅ Benefits

- ✅ **Fully Automated** - No manual work
- ✅ **Professional Quality** - DALL-E 3 images
- ✅ **8 Different Angles** - Complete coverage
- ✅ **Cost-Effective** - $0.32 for 8 images
- ✅ **Ready to Use** - PNG format, proper naming
- ✅ **Integrated** - Part of crew workflow

---

## 📚 Documentation

- **Full Guide:** `DALLE_IMAGE_GENERATION.md`
- **Technical Details:** `IMAGE_GENERATION_SUMMARY.md`
- **General Info:** `README.md`

---

## 🆘 Support

**Get API Key:** https://platform.openai.com/api-keys
**Check Usage:** https://platform.openai.com/usage
**API Status:** https://status.openai.com/

---

## 🎬 Workflow

```
Run Crew
   ↓
Research Product
   ↓
Write Script
   ↓
Generate 8 Image Prompts
   ↓
🎨 Generate 8 Images with DALL-E  ← NEW!
   ↓
Create SEO Content
   ↓
Done! Check output/images/
```

---

**That's it! Your crew now automatically generates professional product images!** 🎉

