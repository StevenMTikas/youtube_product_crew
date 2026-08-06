# Gradio GUI Guide

## Overview

The YouTube Product Crew includes a comprehensive Gradio-based web interface for running
the crew, managing URLs and affiliate links, tracking performance metrics and API costs,
and exporting data.

---

## Launching the GUI

```bash
uv run gui
```

The GUI will open in your default web browser at `http://localhost:7860` (or another
available port, or the port set by the `PORT` environment variable).

---

## Interface Overview

The GUI is a single page organized into six collapsible accordion sections. The first
section is expanded by default; the rest are collapsed until you click them open.

1. **🎬 YouTube Product Crew Management System** (open by default) - Run the crew and
   add an affiliate link in one step
2. **⚡ Performance Metrics** (collapsed) - 7 sub-tabs for execution timing and success
   rate data
3. **💰 API Cost Tracking** (collapsed) - 6 sub-tabs for per-execution and monthly API
   cost data
4. **📝 Content URL Management** (collapsed) - 5 sub-tabs for URL CRUD operations
5. **💰 Manage Existing Affiliate Links** (collapsed) - 3 sub-tabs for viewing/updating/
   deleting affiliate links (adding a new one happens in section 1, see below)
6. **📥 Export Data** (collapsed) - Export output files as a ZIP

There is no separate "Add Affiliate Link" tab: affiliate links are created as a side
effect of running the crew in section 1.

---

## 1. YouTube Product Crew Management System

**Purpose:** Run the crew for a product and save its affiliate link in the same step

**Fields:**
- **Product Name** (required) - Product to research
  - Example: `Amazon Fire TV 65" Omni Mini-LED Series`
- **Affiliate URL** (required) - Your affiliate link
  - Example: `https://amzn.to/abc123`
- **Product Description** (optional) - Product details, saved with the affiliate link
- **Category** (optional) - Product category, saved with the affiliate link

**Buttons:**
- **🚀 Run Product Crew & Add Affiliate Link** - Saves the affiliate link to the database,
  then runs the full crew workflow (async)
- **🔄 Reset Form** - Clears all fields and the results box

**What Happens:**
1. Affiliate link is saved to the database (or a warning is shown if that fails)
2. The crew runs via the async hybrid pipeline (research agents in parallel, then content
   tasks, then image generation)
3. Results stream into the "Crew Execution Results" textbox as they happen
4. On success, the output paths for the compiled background and deliverable files are
   shown, along with any partial research/content task errors

**Output Files (GUI runs only):**
- `background/{product_slug}_background.md` - combined research, final report, image
  prompts, and image generation report
- `output/{product_slug}_deliverable.md` - combined title, keywords, description, script
- `output/images/{product_name}_1.png` … `_8.png` - the 8 generated product images
- The individual source files (`script.md`, `keywords.md`, `openai_research.md`, etc.)
  are deleted once the two files above are compiled

**Tips:**
- Be patient - the crew run can take several minutes
- Check the console/logs for detailed progress
- If the async pipeline fails, the GUI automatically falls back to the sequential
  `run_crew_for_product()` runner

**Cost:** Roughly $0.50/run (image generation with 8 DALL-E 3 standard-quality images is
about $0.32 of that; see [DALL-E Image Generation](DALLE_IMAGE_GENERATION.md) for the
current cost breakdown)

---

## 2. Performance Metrics

**Purpose:** Monitor execution timing, task performance, and success rates using data
recorded to the execution metrics database

### 📊 Execution Metrics

Enter an execution ID (shown in the crew execution results, e.g.
`exec_20241122_123456_abcd1234`) and click "Get Execution Metrics" to see detailed
timing/status for that run.

### 📈 Performance Summary

Click "Get Performance Summary" for an overview built from the most recent executions
(success rate, average duration, etc.).

### 📦 Product Metrics

Enter a product name to see metrics aggregated across all executions for that product.

### ⚙️ Task Performance

Optionally enter a task name (e.g. `script_writing_task`) to see per-task performance
stats; leave it blank to see stats for all tasks.

### 🏃 Speed Analysis

Two side-by-side panels showing the slowest and fastest executions. Each has a slider
(5-50, step 5) for how many executions to display.

### 📅 Monthly Metrics

Optionally enter a year and/or month (1-12); leave blank to default to the current
year/month.

### 📥 Export Metrics

Export metrics to CSV or JSON, optionally filtered by product name.

---

## 3. API Cost Tracking

**Purpose:** Monitor per-execution and monthly API spend using data recorded to the
cost tracking database

### 📊 Execution Cost

Enter an execution ID to see the cost breakdown for that run.

### 📅 Monthly Costs

Optionally enter a year and/or month; leave blank to default to the current year/month.

### 📋 Recent Executions

Slider (5-50, step 5) for how many recent executions to list along with their costs.

### 🚨 Budget Alerts

Enter a budget limit (USD, default `100.0`) and choose a period (`daily`, `monthly`, or
`total`), then click "Check Budget" to see whether you're within budget.

### 📈 Statistics

Click "Get Statistics" for overall cost statistics across all recorded executions.

### 📥 Export Cost Data

Export cost data to CSV or JSON, optionally filtered by execution ID.

---

## 4. Content URL Management

### ➕ Add New URL Tab

**Purpose:** Add new content URLs to the database

**Fields:**
- **URL** (required) - The full URL
  - Example: `https://www.youtube.com/watch?v=abc123`
- **Title** (required) - Descriptive title
  - Example: `Amazon Fire TV Review - TechRadar`
- **Keywords** (optional) - Comma-separated keywords
  - Example: `amazon, fire tv, review, 4k`
  - Auto-normalized to lowercase
- **Content Type** (required, dropdown, defaults to `other`)
  - Options: `youtube`, `social`, `other`
- **Description** (optional) - Detailed description

**Usage:**
1. Fill in required fields (URL and Title)
2. Add optional fields as needed
3. Click "Add URL"
4. Success message shows URL ID

**Tips:**
- Use descriptive titles for easy searching
- Add relevant keywords for better matching
- Keywords are automatically normalized

### 📋 View URLs Tab

**Purpose:** Browse, search, and export stored URLs (this tab combines browsing and
search - there is no separate "Search URLs" tab)

**Features:**
- **Filter by Content Type** dropdown - `all`, `youtube`, `social`, `other`
- **Refresh** button - reloads data using the current filter
- **Search** box + **Search** button - searches title, keywords, and description
  (case-insensitive, replaces the table with matching results)
- **📥 Export to JSON** / **📥 Export to CSV** buttons
- **Table Display** - Shows all URL details

**Columns:**
- ID, URL, Title, Keywords, Content Type, Description, Status

**Usage:**
1. Select a content type filter and click "Refresh", OR enter a search term and click
   "Search"
2. Browse the resulting table
3. Use the export buttons to save the current dataset to disk

**Tips:**
- Search is case-insensitive and matches partial text
- Click refresh after adding/updating URLs
- Note the ID for update/delete operations

### ✏️ Update URL Tab

**Purpose:** Modify existing URLs

**Fields:**
- **URL ID** (required) - ID of URL to update
- **New URL** (optional)
- **New Title** (optional)
- **New Keywords** (optional)
- **New Content Type** (optional, dropdown: `youtube`, `social`, `other`)
- **New Description** (optional)

**Usage:**
1. Enter URL ID (from View URLs tab)
2. Fill in fields you want to change
3. Leave fields blank to keep existing values
4. Click "Update URL"

**Tips:**
- Only filled fields are updated
- Get the ID from the View URLs tab
- Verify the update in the View URLs tab

### 🗑️ Delete URL Tab

**Purpose:** Remove URLs from database

**Fields:**
- **URL ID** (required) - ID of URL to delete

**Usage:**
1. Enter URL ID
2. Click "Delete URL"

**Warning:** This is permanent!

### 🔍 Product URL Search Tab

**Purpose:** Find URLs relevant to a specific product (used behind the scenes by the
crew's research/description tasks)

**Fields:**
- **Product Name** - Product to search for

**Usage:**
1. Enter a product name and click "Find URLs"
2. Results are shown in a table (ID, URL, Title, Keywords, Type, Description)

---

## 5. Manage Existing Affiliate Links

There is no "Add Affiliate Link" tab here - new affiliate links are created by running
the crew in section 1 (product name + affiliate URL + optional description/category are
saved to the database as the first step of that run).

### 📋 View Affiliate Links Tab

**Purpose:** Browse, search, and export affiliate links (search is combined into this
tab, not a separate one)

**Features:**
- **Search** box + **Search** button - searches product name, description, and category
- **Refresh** button - reloads all active links
- **📥 Export to JSON** / **📥 Export to CSV** buttons
- **Table Display** - Shows all link details

**Columns:**
- ID, Product Name, Affiliate URL, Category, Product Description, Status

### ✏️ Update Affiliate Link Tab

**Purpose:** Modify existing affiliate links

**Fields:**
- **Link ID** (required) - ID of link to update
- **Product Name** (optional) - New product name
- **Affiliate URL** (optional) - New affiliate URL
- **Product Description** (optional) - New description
- **Category** (optional) - New category

**Usage:**
1. Enter Link ID
2. Fill in fields to change
3. Leave fields blank to keep existing values
4. Click "Update Affiliate Link"

### 🗑️ Delete Affiliate Link Tab

**Purpose:** Remove affiliate links

**Fields:**
- **Link ID** (required) - ID of link to delete

**Usage:**
1. Enter Link ID
2. Click "Delete Affiliate Link"

**Warning:** Permanent deletion!

---

## 6. Export Data

**Purpose:** Export the compiled `output/` files (background and deliverable markdown,
plus generated images) as a ZIP archive

**Fields:**
- **Product Name** (optional) - Leave empty to export all output files, or enter a
  product name to filter the export

**Usage:**
1. (Optional) Enter a product name to filter
2. Click "📦 Export Output Files (ZIP)"
3. Result message shows the path to the generated ZIP file

---

## Tips & Best Practices

### General Tips

1. **Use Refresh** - Always refresh after adding/updating
2. **Note IDs** - Write down IDs for update/delete
3. **Descriptive Names** - Use clear, searchable names
4. **Keywords Matter** - Add relevant keywords
5. **Check Output** - Verify changes in the View tabs

### URL Management Tips

1. **Use the Right Content Type** - Only `youtube`, `social`, and `other` are valid
2. **Rich Keywords** - Add multiple relevant keywords
3. **Full Descriptions** - Help future searching
4. **Keep Active** - Only deactivate if needed

### Affiliate Link Tips

1. **Full Product Names** - Include model numbers so the crew's fuzzy match finds them
2. **Short URLs** - Use URL shorteners
3. **Categorize** - Consistent category names
4. **Add via the Crew Run form** - There's no standalone "add" tab; use section 1

### Crew Execution Tips

1. **Check API Keys** - Ensure keys are set in `.env`
2. **Check Credits** - Verify OpenAI credits
3. **Be Patient** - Runs can take several minutes
4. **Monitor Console** - Watch logs for errors
5. **Check Output** - Verify the background/deliverable files and images were created

---

## Troubleshooting

### GUI Won't Start

**Error:** Port already in use

**Solution:** Gradio will attempt to bind to the configured port (`127.0.0.1:7860` by
default, or `0.0.0.0:$PORT` if the `PORT` environment variable is set); free the port or
set `PORT` to an available one.

### No Data Showing

**Solution:**
1. Click "Refresh" in the relevant tab
2. Check the database files exist: `ls src/*.db`
3. Add sample data: `python setup.py --all`

### Update/Delete Not Working

**Solution:**
1. Verify the ID is correct
2. Check the ID exists in the View tab
3. Ensure the database file is writable

### Crew Execution Fails

**Solutions:**
1. Check API key: `echo $OPENAI_API_KEY`
2. Verify credits at https://platform.openai.com/usage
3. Check console/logs for detailed errors
4. Ensure the `output/` directory is writable (it is created automatically if missing)

### Images Not Generated

**Solutions:**
1. Check `OPENAI_API_KEY` is set
2. Verify sufficient OpenAI credits
3. Check DALL-E rate limits
4. Review the "Image Generation Report" section of the compiled background file (or
   `output/image_generation_report.md` if you ran via the CLI path, which does not
   compile/delete the per-file outputs)

---

## Advanced Features

### Batch Operations

The GUI doesn't support batch operations directly. Use Python code for bulk operations
(see [URL Management](URL_MANAGEMENT.md) and [Affiliate Link Management](AFFILIATE_LINK_MANAGEMENT.md)),
export/import via JSON, or access the SQLite databases directly.

### Custom Filters

The View tabs support content-type filtering (URLs) and text search (both URLs and
affiliate links). For anything more advanced, use Python code with custom queries or
access the database directly.

---

## Summary

The GUI provides:
- ✅ One-click crew execution with affiliate-link creation
- ✅ Performance metrics and API cost dashboards
- ✅ URL and affiliate link management
- ✅ CSV/JSON export for URLs, affiliate links, metrics, and costs
- ✅ ZIP export of generated output files
- ✅ Comprehensive search functionality

**Launch:** `uv run gui`
**Access:** http://localhost:7860

For more information:
- **URL Management:** `URL_MANAGEMENT.md`
- **Affiliate Links:** `AFFILIATE_LINK_MANAGEMENT.md`
- **Setup:** `SETUP_GUIDE.md`
