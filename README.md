# YoutubeProductCrew Crew

Welcome to the YoutubeProductCrew Crew project, powered by [crewAI](https://crewai.com). This multi-agent AI system creates complete YouTube product review content including:

- 📝 Research reports from multiple AI agents
- 🎬 Professional YouTube scripts
- 🔑 SEO-optimized keywords
- 📺 Engaging titles and descriptions
- 🎨 Automated DALL-E image generation (8 professional product images)

The system leverages multiple AI agents working together to produce high-quality, ready-to-use content for YouTube product reviews.

## Installation

Ensure you have Python >=3.10 <3.14 installed on your system. This project uses [UV](https://docs.astral.sh/uv/) for dependency management and package handling, offering a seamless setup and execution experience.

First, if you haven't already, install uv:

```bash
pip install uv
```

Next, navigate to your project directory and install the dependencies:

(Optional) Lock the dependencies and install them by using the CLI command:
```bash
crewai install
```

### Initial Setup

**1. Add your `OPENAI_API_KEY` into the `.env` file or environment variables**

This key is required for:
- AI agent operations (the OpenAI-backed research, content, and image-prompt agents use `gpt-4o-mini`)
- **DALL-E image generation** (uses `dall-e-3`)

```bash
# Linux/Mac
export OPENAI_API_KEY="your-api-key-here"

# Windows
setx OPENAI_API_KEY "your-api-key-here"
```

**2. Run the unified setup script to initialize databases and add sample data:**

```bash
# Setup databases and add all sample data
python setup.py --all

# Or setup databases only
python setup.py --databases-only

# Or add specific sample data
python setup.py --sample-urls
python setup.py --sample-affiliates
```

### Customizing

- Modify `src/youtube_product_crew/config/agents.yaml` to define your agents
- Modify `src/youtube_product_crew/config/tasks.yaml` to define your tasks
- Modify `src/youtube_product_crew/crew.py` to add your own logic, tools and specific args
- Modify `src/youtube_product_crew/main.py` to add custom inputs for your agents and tasks
- **Configure application settings** via `config/app_config.yaml` (timeouts, validation limits, logging, cache settings)

## Running the Project

### Run the Crew

To kickstart your crew of AI agents and begin task execution, run this from the root folder of your project:

```bash
$ crewai run
# or
$ uv run youtube_product_crew
```

This command initializes the youtube_product_crew Crew, assembling the agents and assigning them tasks as defined in your configuration.

**Output includes:**
- Research reports (`output/openai_research.md`, `deepseek_research.md`, `gemini_research.md`)
- Final research summary (`output/final_report.md`)
- YouTube script (`output/script.md`)
- SEO keywords (`output/keywords.md`)
- Video title (`output/title.md`)
- Video description (`output/description.md`)
- Image prompts (`output/image_prompts.md`)
- **Generated images** (`output/images/{product_name}_1.png` through `{product_name}_8.png`)
- Image generation report (`output/image_generation_report.md`)

### Run the GUI

To launch the full management interface:

```bash
$ uv run gui
```

This opens a Gradio interface where you can run the crew for a specific product (with an affiliate link attached), manage content URLs and affiliate links, and review performance-metrics and API-cost dashboards for past executions.

**Note:** crew runs started from the GUI produce different output files than the plain `crewai run` CLI path above. After a GUI run, the individual per-section files (research reports, script, keywords, etc.) are compiled into two consolidated files and then removed:
- `background/{product_slug}_background.md` — research reports, final report, image prompts, and the image-generation report
- `output/{product_slug}_deliverable.md` — script, keywords, title, and description

The CLI path (`crewai run`) does not do this compilation step, so it leaves the individual files listed above in place.

## Deployment

This project runs as a persistent `systemd` service on a free-tier Google Cloud Compute Engine VM (`e2-micro`) — `wsgi.py` is the entry point the service runs. See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for full setup, access, and troubleshooting details, including why Render and Hugging Face Spaces were tried and dropped first.

- **Secrets:** `OPENAI_API_KEY`, `DEEPSEEK_API_KEY` (optional), and `GOOGLE_API_KEY` (optional) live in a `.env` file directly on the VM, never committed to the repo.
- **Storage:** the VM has a real persistent disk, so `cache/` and the cost/metrics SQLite databases persist normally across restarts and reboots.
- `render.yaml` is a leftover from the original Render deployment and is no longer used.

## Features

### 💾 Research Result Caching

The system automatically caches research results to save API costs and improve performance.

**Benefits:**
- Reuses research results for the same product (no duplicate API calls)
- Configurable cache expiration (default: 7 days)
- Automatic cache management
- Significant cost savings on repeated runs

**Configuration:**
- Enable/disable caching in `config/app_config.yaml`
- Adjust cache duration and behavior
- Cache is stored in `cache/` directory

### 🎨 Automated Image Generation

The crew automatically generates 8 professional product images using DALL-E 3!

**What you get:**
- 8 different product images (main shot, lifestyle, close-ups, different angles, etc.)
- Automatically saved to `output/images/` directory
- Named as `{product_name}_1.png` through `{product_name}_8.png`
- Cost: ~$0.32 per run (8 images × $0.04 each)

**See `DALLE_IMAGE_GENERATION.md` for detailed documentation.**

### 📊 Database Management

- Store and manage YouTube content URLs
- Track affiliate links for products
- Search and filter functionality
- Active/inactive status tracking

### 💰 API Cost Tracking

The GUI's "API Cost Tracking" section records and reports on OpenAI API spend per execution.

- Per-execution cost breakdown, monthly cost summaries, and recent-execution history
- Budget alerts and overall cost statistics
- Export cost data to CSV or JSON

### ⚡ Performance Metrics

The GUI's "Performance Metrics" section tracks crew execution performance over time.

- Per-execution and per-product metrics, task-level performance, and fastest/slowest execution comparisons
- Monthly performance summaries
- Export metrics data to CSV or JSON

### 🤖 Multi-Agent Research

- OpenAI research agent (`gpt-4o-mini`) — technical specifications and performance
- DeepSeek research agent (`deepseek-chat`) — user experience and practical usage
- Gemini research agent (`gemini-2.5-flash`) — market trends and consumer insights
- Research manager (`gpt-4o-mini`) to synthesize findings into a final report

### ✍️ Content Creation

- Professional YouTube script writing
- SEO keyword optimization
- Click-worthy title generation
- Comprehensive video descriptions

## 📚 Documentation

Comprehensive documentation is available in the `docs/` folder:

### Quick Links
- **[Complete Documentation Index](docs/README.md)** - Start here!
- **[Setup Guide](docs/SETUP_GUIDE.md)** - Installation and configuration
- **[Quick Start](docs/QUICK_START.md)** - Get up and running fast
- **[Environment Configuration](docs/ENV_CONFIGURATION.md)** - Environment variables and app settings
- **[URL Management](docs/URL_MANAGEMENT.md)** - Managing content URLs
- **[Affiliate Link Management](docs/AFFILIATE_LINK_MANAGEMENT.md)** - Managing affiliate links
- **[DALL-E Image Generation](docs/DALLE_IMAGE_GENERATION.md)** - Automatic image generation
- **[GUI Guide](docs/GUI_GUIDE.md)** - Using the Gradio interface
- **[Code Style Guide](docs/CODE_STYLE.md)** - Coding conventions and standards

### By Topic
- **Installation:** See [Setup Guide](docs/SETUP_GUIDE.md)
- **Database Management:** See [URL Management](docs/URL_MANAGEMENT.md) and [Affiliate Link Management](docs/AFFILIATE_LINK_MANAGEMENT.md)
- **Image Generation:** See [DALL-E Image Generation](docs/DALLE_IMAGE_GENERATION.md)
- **Code Details:** See [Refactoring Summary](docs/REFACTORING_SUMMARY.md)

---

## Understanding Your Crew

The youtube_product_crew Crew is composed of multiple AI agents, each with unique roles, goals, and tools. These agents collaborate on a series of tasks, defined in `src/youtube_product_crew/config/tasks.yaml`, leveraging their collective skills to achieve complex objectives. The `src/youtube_product_crew/config/agents.yaml` file outlines the capabilities and configurations of each agent in your crew.

## Support

For support, questions, or feedback regarding the YoutubeProductCrew Crew or crewAI.
- Visit our [documentation](https://docs.crewai.com)
- Reach out to us through our [GitHub repository](https://github.com/joaomdmoura/crewai)
- [Join our Discord](https://discord.com/invite/X4JWnZnxPb)
- [Chat with our docs](https://chatg.pt/DWjSBZn)

Let's create wonders together with the power and simplicity of crewAI.
