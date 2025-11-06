# Gradio GUI Guide

## Overview

The YouTube Product Crew includes a comprehensive Gradio-based web interface for managing URLs, affiliate links, and running the crew.

---

## Launching the GUI

```bash
uv run gui
```

The GUI will open in your default web browser at `http://localhost:7860` (or another available port).

---

## Interface Overview

The GUI is organized into tabs for different functions:

### URL Management Tabs
1. **Add URL** - Add new content URLs
2. **View URLs** - Browse all URLs
3. **Search URLs** - Search for specific URLs
4. **Update URL** - Modify existing URLs
5. **Delete URL** - Remove URLs

### Affiliate Link Management Tabs
6. **Add Affiliate Link** - Add new affiliate links
7. **View Affiliate Links** - Browse all links
8. **Search Affiliate Links** - Search for specific links
9. **Update Affiliate Link** - Modify existing links
10. **Delete Affiliate Link** - Remove links

### Crew Execution Tab
11. **Run Product Crew & Add Affiliate Link** - Run the crew with affiliate link

---

## URL Management

### Add URL Tab

**Purpose:** Add new content URLs to the database

**Fields:**
- **URL** (required) - The full URL
  - Example: `https://www.youtube.com/watch?v=abc123`
  
- **Title** (required) - Descriptive title
  - Example: `Amazon Fire TV Review - TechRadar`
  
- **Keywords** (optional) - Comma-separated keywords
  - Example: `amazon, fire tv, review, 4k`
  - Auto-normalized to lowercase
  
- **Content Type** (optional) - Select from dropdown
  - Options: youtube, article, blog, video, other
  
- **Description** (optional) - Detailed description
  - Example: `Comprehensive review covering features and performance`

**Usage:**
1. Fill in required fields (URL and Title)
2. Add optional fields as needed
3. Click "Add URL"
4. Success message shows URL ID

**Tips:**
- Use descriptive titles for easy searching
- Add relevant keywords for better matching
- Keywords are automatically normalized

### View URLs Tab

**Purpose:** Browse all stored URLs

**Features:**
- **Content Type Filter** - Filter by type (all, youtube, article, etc.)
- **Refresh Button** - Reload data from database
- **Table Display** - Shows all URL details

**Columns:**
- ID
- Title
- URL
- Content Type
- Keywords
- Description
- Status (Active/Inactive)

**Usage:**
1. Select content type filter (default: all)
2. Click "Refresh" to load data
3. Browse the table

**Tips:**
- Use filter to narrow down results
- Click refresh after adding/updating URLs
- Note the ID for update/delete operations

### Search URLs Tab

**Purpose:** Find specific URLs

**Fields:**
- **Search Term** - Text to search for

**Search Scope:**
- Title
- Keywords
- Description

**Usage:**
1. Enter search term
2. Click "Search URLs"
3. View matching results in table

**Examples:**
- Search "amazon" - Finds all Amazon-related URLs
- Search "review" - Finds all review content
- Search "4k" - Finds 4K-related content

**Tips:**
- Search is case-insensitive
- Partial matches work
- Searches across multiple fields

### Update URL Tab

**Purpose:** Modify existing URLs

**Fields:**
- **URL ID** (required) - ID of URL to update
- **URL** (optional) - New URL
- **Title** (optional) - New title
- **Keywords** (optional) - New keywords
- **Content Type** (optional) - New content type
- **Description** (optional) - New description

**Usage:**
1. Enter URL ID (from View URLs tab)
2. Fill in fields you want to change
3. Leave fields blank to keep existing values
4. Click "Update URL"

**Tips:**
- Only filled fields are updated
- Get ID from View URLs tab
- Verify update in View URLs tab

### Delete URL Tab

**Purpose:** Remove URLs from database

**Fields:**
- **URL ID** (required) - ID of URL to delete

**Usage:**
1. Enter URL ID
2. Click "Delete URL"
3. Confirm deletion

**Warning:** This is permanent!

**Tips:**
- Double-check ID before deleting
- Consider deactivating instead of deleting
- Refresh View URLs to confirm deletion

---

## Affiliate Link Management

### Add Affiliate Link Tab

**Purpose:** Add new affiliate links

**Fields:**
- **Product Name** (required) - Name of product
  - Example: `Amazon Fire TV 65" Omni Mini-LED Series`
  
- **Affiliate URL** (required) - Your affiliate link
  - Example: `https://amzn.to/abc123`
  
- **Product Description** (optional) - Product details
  - Example: `65-inch 4K Mini-LED Smart TV with Alexa`
  
- **Category** (optional) - Product category
  - Example: `Electronics`

**Usage:**
1. Fill in product name and affiliate URL
2. Add optional description and category
3. Click "Add Affiliate Link"
4. Success message shows link ID

**Tips:**
- Use full product names
- Use shortened URLs (amzn.to, bit.ly)
- Add descriptions for better organization

### View Affiliate Links Tab

**Purpose:** Browse all affiliate links

**Features:**
- **Refresh Button** - Reload data
- **Table Display** - Shows all link details

**Columns:**
- ID
- Product Name
- Affiliate URL
- Product Description
- Category
- Status (Active/Inactive)

**Usage:**
1. Click "Refresh" to load data
2. Browse the table
3. Note IDs for update/delete

### Search Affiliate Links Tab

**Purpose:** Find specific affiliate links

**Fields:**
- **Search Term** - Text to search for

**Search Scope:**
- Product Name
- Product Description
- Category

**Usage:**
1. Enter search term
2. Click "Search Affiliate Links"
3. View matching results

**Examples:**
- Search "fire tv" - Finds Fire TV products
- Search "electronics" - Finds electronics category
- Search "amazon" - Finds Amazon products

### Update Affiliate Link Tab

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
3. Leave fields blank to keep existing
4. Click "Update Affiliate Link"

### Delete Affiliate Link Tab

**Purpose:** Remove affiliate links

**Fields:**
- **Link ID** (required) - ID of link to delete

**Usage:**
1. Enter Link ID
2. Click "Delete Affiliate Link"
3. Confirm deletion

**Warning:** Permanent deletion!

---

## Run Product Crew & Add Affiliate Link

**Purpose:** Run the crew and generate all content

**Fields:**
- **Product Name** (required) - Product to research
  - Example: `Amazon Fire TV 65" Omni Mini-LED Series`
  
- **Affiliate URL** (required) - Your affiliate link
  - Example: `https://amzn.to/abc123`
  
- **Product Description** (optional) - Product details
  
- **Category** (optional) - Product category

**What Happens:**
1. Affiliate link is saved to database
2. Crew starts running (this takes several minutes)
3. Progress updates shown in real-time
4. All output files generated
5. Success message with file locations

**Output Files:**
- Research reports (3 agents + final)
- YouTube script
- Image prompts
- **8 generated images** (in output/images/)
- Image generation report
- SEO keywords
- Video title
- Video description

**Usage:**
1. Fill in product name and affiliate URL
2. Add optional fields
3. Click "Run Crew"
4. Wait for completion (5-10 minutes)
5. Check output folder

**Tips:**
- Be patient - crew takes time
- Check console for detailed progress
- All files saved to `output/` directory
- Images saved to `output/images/`

**Cost:** ~$0.52 per run
- Research: ~$0.20
- Image generation: ~$0.32

---

## Tips & Best Practices

### General Tips

1. **Use Refresh** - Always refresh after adding/updating
2. **Note IDs** - Write down IDs for update/delete
3. **Descriptive Names** - Use clear, searchable names
4. **Keywords Matter** - Add relevant keywords
5. **Check Output** - Verify changes in View tabs

### URL Management Tips

1. **Organize by Type** - Use content_type consistently
2. **Rich Keywords** - Add multiple relevant keywords
3. **Full Descriptions** - Help future searching
4. **Keep Active** - Only deactivate if needed

### Affiliate Link Tips

1. **Full Product Names** - Include model numbers
2. **Short URLs** - Use URL shorteners
3. **Categorize** - Consistent category names
4. **Update Regularly** - Keep links current

### Crew Execution Tips

1. **Check API Keys** - Ensure keys are set
2. **Check Credits** - Verify OpenAI credits
3. **Be Patient** - Takes 5-10 minutes
4. **Monitor Console** - Watch for errors
5. **Check Output** - Verify all files created

---

## Keyboard Shortcuts

- **Tab** - Move between fields
- **Enter** - Submit form (in most fields)
- **Ctrl+R** - Refresh page

---

## Troubleshooting

### GUI Won't Start

**Error:** Port already in use

**Solution:** Gradio will automatically find available port

### No Data Showing

**Solution:**
1. Click "Refresh" button
2. Check database exists: `ls src/*.db`
3. Add sample data: `python setup.py --all`

### Update/Delete Not Working

**Solution:**
1. Verify ID is correct
2. Check ID exists in View tab
3. Ensure database is writable

### Crew Execution Fails

**Solutions:**
1. Check API key: `echo $OPENAI_API_KEY`
2. Verify credits at https://platform.openai.com/usage
3. Check console for detailed errors
4. Ensure output directory exists

### Images Not Generated

**Solutions:**
1. Check OpenAI API key set
2. Verify sufficient credits
3. Check rate limits (5 images/min free tier)
4. Review `output/image_generation_report.md`

---

## Advanced Features

### Batch Operations

While the GUI doesn't support batch operations directly, you can:
1. Use Python code for bulk operations
2. Export/import via JSON
3. Use database tools directly

### Custom Filters

The View tabs support basic filtering. For advanced filtering:
1. Use Search functionality
2. Use Python code with custom queries
3. Access database directly

---

## Summary

The GUI provides:
- ✅ Easy URL management
- ✅ Simple affiliate link management
- ✅ One-click crew execution
- ✅ Real-time progress updates
- ✅ Comprehensive search functionality
- ✅ Intuitive interface

**Launch:** `uv run gui`
**Access:** http://localhost:7860

For more information:
- **URL Management:** `URL_MANAGEMENT.md`
- **Affiliate Links:** `AFFILIATE_LINK_MANAGEMENT.md`
- **Setup:** `SETUP_GUIDE.md`

