# YouTube Product Crew - Complete Setup Guide

## Overview

This guide will walk you through setting up the YouTube Product Crew from scratch.

---

## Prerequisites

### Required Software

1. **Python** (>=3.10, <3.14)
   - Download: https://www.python.org/downloads/
   - Verify: `python --version`

2. **UV** (Python package manager)
   - Install: `pip install uv`
   - Verify: `uv --version`

3. **Git** (optional, for cloning)
   - Download: https://git-scm.com/downloads

### Required API Keys

1. **OpenAI API Key**
   - Get it: https://platform.openai.com/api-keys
   - Used for: AI agents, DALL-E image generation
   - Cost: Pay-as-you-go (GPT-4, DALL-E)

2. **Other API Keys** (optional)
   - DeepSeek API key (for DeepSeek agent)
   - Google Gemini API key (for Gemini agent)

---

## Step-by-Step Setup

### 1. Install UV

```bash
pip install uv
```

### 2. Navigate to Project Directory

```bash
cd D:/Python/Projects/youtube_product_crew
```

### 3. Install Dependencies

```bash
# Install all dependencies
uv sync

# Or use crewai command
crewai install
```

`uv sync` installs the dependencies declared in `pyproject.toml`:
- crewai[tools] - Multi-agent framework
- sqlalchemy - Database ORM
- gradio - Web UI framework
- pydantic - Data validation
- openai - OpenAI API client
- requests - HTTP library
- python-dotenv - Environment variable loader

`requirements.txt` (a separate manifest, used for non-uv/pip-based installs, e.g. some
deployment targets) additionally lists `aiofiles`, `aiohttp`, and `sqlalchemy[asyncio]`
for the async crew-execution pipeline. There is no `asyncpg` dependency anywhere in this
project (checked `pyproject.toml`, `requirements.txt`, and `uv.lock`) — SQLite is the
only database backend actually used.

### 4. Set Up Environment Variables

#### Option A: Using .env File (Recommended)

Create a `.env` file in the project root:

```bash
# .env file
OPENAI_API_KEY=your-openai-api-key-here
DEEPSEEK_API_KEY=your-deepseek-api-key-here  # Optional
GOOGLE_API_KEY=your-google-api-key-here      # Optional
```

#### Option B: Using System Environment Variables

**Linux/Mac:**
```bash
export OPENAI_API_KEY="your-openai-api-key-here"
export DEEPSEEK_API_KEY="your-deepseek-api-key-here"
export GOOGLE_API_KEY="your-google-api-key-here"
```

**Windows (PowerShell):**
```powershell
$env:OPENAI_API_KEY="your-openai-api-key-here"
$env:DEEPSEEK_API_KEY="your-deepseek-api-key-here"
$env:GOOGLE_API_KEY="your-google-api-key-here"
```

**Windows (Command Prompt):**
```cmd
setx OPENAI_API_KEY "your-openai-api-key-here"
setx DEEPSEEK_API_KEY "your-deepseek-api-key-here"
setx GOOGLE_API_KEY "your-google-api-key-here"
```

### 5. Initialize Databases

Run the unified setup script:

```bash
# Setup everything (databases + sample data)
python setup.py --all

# Or setup only databases
python setup.py --databases-only

# Or add sample data separately
python setup.py --sample-urls
python setup.py --sample-affiliates
```

**What this does:**
- Creates `src/content_urls.db` (URL database)
- Creates `src/affiliate_links.db` (affiliate link database)
- Optionally adds sample data for testing

### 6. Verify Installation

```bash
# Test Python imports
python -c "from youtube_product_crew.crew import YoutubeProductCrew; print('✅ Installation successful!')"

# Test GUI launch
uv run gui
```

---

## Configuration

### Agent Configuration

Edit `src/youtube_product_crew/config/agents.yaml` to customize agents:

```yaml
openai_research_agent:
  role: >
    OpenAI Technical Research Analyst
  goal: >
    Conduct in-depth technical research on {product_name}...
  backstory: >
    You are an OpenAI-powered product research analyst...
  model: openai/gpt-4o-mini
```

### Task Configuration

Edit `src/youtube_product_crew/config/tasks.yaml` to customize tasks:

```yaml
openai_research:
  description: >
    Research {product_name} comprehensively...
  expected_output: >
    A detailed research report...
  agent: openai_research_agent
  output_file: output/openai_research.md
```

### DALL-E Image Settings

In `tasks.yaml`, adjust image generation settings:

```yaml
image_generation_task:
  description: >
    ...
    - model: dall-e-3        # or dall-e-2
    - size: 1024x1024        # or 1792x1024, 1024x1792
    - quality: standard      # or hd
```

### App-Level Configuration

`config/app_config.yaml` (at the project root - **not** the same file as
`src/youtube_product_crew/config/agents.yaml`/`tasks.yaml` above) holds runtime
settings that aren't specific to any one agent or task:

```yaml
api:
  openai_timeout: 60
  image_download_timeout: 30
image_generation:
  default_model: "dall-e-3"
  default_size: "1024x1024"
  default_quality: "standard"
  max_prompts: 8
database:
  default_db_name: "content_urls.db"
  affiliate_db_name: "affiliate_links.db"
server:
  default_port: 7860
validation:
  max_search_results: 100
  max_title_length: 200
  # ...and other length/limit settings
cache:
  enabled: true
  duration_hours: 168   # 7 days
```

Edit this file to change timeouts, validation limits, server port, or caching behavior
without touching code.

---

## Directory Structure

After setup, your project should look like this:

```
youtube_product_crew/
├── docs/                           # Documentation
│   ├── SETUP_GUIDE.md             # This file
│   ├── URL_MANAGEMENT.md
│   ├── AFFILIATE_LINK_MANAGEMENT.md
│   ├── DALLE_IMAGE_GENERATION.md
│   └── ...
├── config/
│   └── app_config.yaml            # App-level settings: timeouts, validation limits,
│                                   # cache, image generation defaults, server, paths
├── src/
│   ├── content_urls.db            # URL database
│   ├── affiliate_links.db         # Affiliate link database
│   └── youtube_product_crew/
│       ├── config/
│       │   ├── agents.yaml        # CrewAI agent definitions (different from config/app_config.yaml above)
│       │   └── tasks.yaml         # CrewAI task definitions
│       ├── tools/
│       │   ├── image_generator.py
│       │   └── dalle_tool.py
│       ├── crew.py
│       ├── database.py
│       ├── affiliate_database.py
│       ├── gui.py
│       └── main.py
├── background/                     # Compiled background files (GUI runs only)
├── output/                         # Generated content
│   └── images/                     # Generated images
├── .env                            # Environment variables
├── pyproject.toml                  # Dependencies
├── setup.py                        # Setup script
└── README.md
```

---

## First Run

### Option 1: Run via Command Line

```bash
# Run with default product
uv run youtube_product_crew

# Or use crewai command
crewai run
```

**Note:** This path calls the crew directly (`YoutubeProductCrew(...).crew().kickoff()`)
and leaves the original flat output files (`openai_research.md`, `script.md`, etc.) in
`output/` — see "Output Files" below.

### Option 2: Run via GUI

```bash
# Launch GUI
uv run gui

# Then in the "🎬 YouTube Product Crew Management System" section, fill in the
# product name and affiliate URL and click "🚀 Run Product Crew & Add Affiliate Link"
```

**Note:** The GUI path additionally compiles the per-file outputs into two consolidated
files (`background/{product}_background.md` and `output/{product}_deliverable.md`) and
deletes the individual source files afterward — see "Output Files" below.

### What Happens

1. **Research Phase**
   - OpenAI agent researches product
   - DeepSeek agent researches product
   - Gemini agent researches product
   - Research manager synthesizes findings

2. **Content Creation Phase** (CLI path runs these sequentially in this order)
   - Script writer creates YouTube script
   - SEO specialist creates keywords
   - Title writer creates video title
   - Description writer creates description (includes affiliate link + relevant URLs)
   - Image prompt generator creates 8 prompts
   - Image generator creates 8 images using DALL-E

3. **Output**
   - All files saved to `output/` directory
   - Images saved to `output/images/`

---

## Output Files

What ends up in `output/` (and `background/`) depends on which path you used to run the crew:

### CLI Path (`uv run youtube_product_crew` / `crewai run`)

This calls `crew().kickoff()` directly and leaves the original flat files in place:

```
output/
├── openai_research.md
├── deepseek_research.md
├── gemini_research.md
├── final_report.md
├── script.md
├── keywords.md
├── title.md
├── description.md
├── image_prompts.md
├── image_generation_report.md
└── images/                        # Generated images
    ├── {product_name}_1.png
    ├── {product_name}_2.png
    └── ... (8 total)
```

### GUI Path (`uv run gui` → "Run Product Crew & Add Affiliate Link")

The GUI path (`crew_runner.run_crew_for_product()` / `async_crew_runner.run_crew_hybrid()`)
additionally compiles the per-file outputs into two consolidated files and then **deletes**
the individual source files listed above (`openai_research.md`, `script.md`, etc.):

```
background/                                    # Top-level dir, sibling of output/
└── {product_slug}_background.md               # Research + final report + image prompts + image report

output/
├── {product_slug}_deliverable.md               # Title + keywords + description + script
└── images/                                     # Generated images (NOT deleted)
    ├── {product_name}_1.png
    ├── {product_name}_2.png
    └── ... (8 total)
```

`{product_slug}` is the product name lowercased with non-alphanumeric characters
collapsed to underscores (e.g. "Amazon Fire TV" → `amazon_fire_tv`).

---

## Troubleshooting

### "Module not found" errors

```bash
# Reinstall dependencies
uv sync
```

### "API key not found"

```bash
# Check if API key is set
echo $OPENAI_API_KEY  # Linux/Mac
echo %OPENAI_API_KEY%  # Windows

# Set it if missing
export OPENAI_API_KEY="your-key"  # Linux/Mac
setx OPENAI_API_KEY "your-key"    # Windows
```

### "Database not found"

```bash
# Reinitialize databases
python setup.py --databases-only
```

### "No such file or directory: output/"

The `output/` directory is created automatically. If missing:

```bash
mkdir output
mkdir output/images
```

### GUI won't start

```bash
# Check if port 7860 is available
# Gradio will automatically find an available port

# Try launching again
uv run gui
```

### Image generation fails

**Check API key:**
```bash
echo $OPENAI_API_KEY
```

**Check credits:**
- Visit https://platform.openai.com/usage
- Ensure you have sufficient credits

**Check rate limits:**
- Free tier: 5 images/minute
- Wait 1 minute and try again

---

## Cost Estimation

### Per Run Costs

| Component | Model | Cost |
|-----------|-------|------|
| Research (3 agents) | GPT-4o-mini | ~$0.10 |
| Script Writing | GPT-4o-mini | ~$0.05 |
| SEO Content | GPT-4o-mini | ~$0.05 |
| Image Generation (8 images) | DALL-E 3 | ~$0.32 |
| **Total per run** | | **~$0.52** |

**Note:** Costs vary based on:
- Product complexity
- Research depth
- Model selection
- Image quality settings

---

## Next Steps

1. ✅ **Verify setup** - Run test crew
2. ✅ **Add URLs** - Populate URL database
3. ✅ **Add affiliate links** - Add your affiliate links
4. ✅ **Customize agents** - Edit agents.yaml
5. ✅ **Customize tasks** - Edit tasks.yaml
6. ✅ **Run for real product** - Generate actual content
7. ✅ **Use output** - Create YouTube video!

---

## Additional Resources

### Documentation

- **URL Management:** `docs/URL_MANAGEMENT.md`
- **Affiliate Links:** `docs/AFFILIATE_LINK_MANAGEMENT.md`
- **Image Generation:** `docs/DALLE_IMAGE_GENERATION.md`
- **GUI Guide:** `docs/GUI_GUIDE.md`
- **Refactoring Details:** `docs/REFACTORING_SUMMARY.md`

### External Links

- **CrewAI Docs:** https://docs.crewai.com/
- **OpenAI API:** https://platform.openai.com/docs/
- **Gradio Docs:** https://www.gradio.app/docs/

---

## Support

For issues or questions:
1. Check documentation in `docs/` folder
2. Review error messages carefully
3. Verify API keys and credits
4. Check database files exist
5. Ensure all dependencies installed

---

## Summary

✅ **Installation:** `uv sync`
✅ **API Keys:** Set OPENAI_API_KEY
✅ **Databases:** `python setup.py --all`
✅ **Run:** `uv run youtube_product_crew`
✅ **GUI:** `uv run gui`
✅ **Output:** Check `output/` directory

**You're ready to create amazing YouTube product review content!** 🎉

