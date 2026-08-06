# URL Management Guide

## Overview

The YouTube Product Crew includes a comprehensive URL management system for storing and organizing YouTube content URLs that can be used as research sources for product reviews.

---

## Database Structure

### ContentURL Model

The system stores URLs with the following fields:

| Field | Type | Description | Required |
|-------|------|-------------|----------|
| `id` | Integer | Auto-generated unique ID | Auto |
| `url` | String | The actual URL | ✅ Yes |
| `title` | String | Descriptive title | ✅ Yes |
| `keywords` | String | Comma-separated keywords | No |
| `content_type` | String | Type of content: `youtube`, `social`, or `other` | Yes (defaults to `other`) |
| `description` | Text | Detailed description | No |
| `is_active` | Boolean | Active/inactive status | Auto (True) |
| `created_at` | DateTime | Creation timestamp | Auto |
| `updated_at` | DateTime | Last update timestamp | Auto |

---

## Managing URLs

### Via GUI (Recommended)

#### Launch the GUI

```bash
uv run gui
```

The GUI provides tabs for all URL operations:

#### 1. Add URL

**Tab:** "Add URL"

**Fields:**
- **URL** (required) - The full URL
- **Title** (required) - Descriptive title
- **Keywords** - Comma-separated keywords (auto-normalized)
- **Content Type** - Select from dropdown (youtube, social, other)
- **Description** - Optional detailed description

**Example:**
```
URL: https://www.youtube.com/watch?v=example123
Title: Amazon Fire TV Review - Tech Channel
Keywords: amazon, fire tv, review, 4k
Content Type: youtube
Description: Comprehensive review of Amazon Fire TV features
```

#### 2. View URLs

**Tab:** "View URLs"

**Features:**
- Filter by content type (all, youtube, social, other)
- Click "Refresh" to reload data
- View all URL details in table format

**Columns Displayed:**
- ID
- Title
- URL
- Content Type
- Keywords
- Description
- Status (Active/Inactive)

#### 3. Search URLs

**Tab:** "Search URLs"

**How to use:**
- Enter search term
- Searches across: title, keywords, description
- Case-insensitive
- Returns matching URLs only

**Example searches:**
- "amazon" - Finds all URLs mentioning Amazon
- "4k tv" - Finds URLs about 4K TVs
- "review" - Finds all review content

#### 4. Update URL

**Tab:** "Update URL"

**Steps:**
1. Enter the URL ID to update
2. Fill in fields you want to change
3. Leave fields blank to keep existing values
4. Click "Update URL"

**Note:** Only non-empty fields will be updated

#### 5. Delete URL

**Tab:** "Delete URL"

**Steps:**
1. Enter the URL ID to delete
2. Click "Delete URL"
3. Confirm the deletion

**Warning:** This permanently removes the URL from the database

---

### Via Python Code

#### Import the Database Manager

```python
from youtube_product_crew.database import db_manager
```

#### Add a URL

```python
url = db_manager.add_url(
    url="https://www.youtube.com/watch?v=example",
    title="Product Review Video",
    keywords="product, review, tech",
    content_type="youtube",
    description="Detailed product review"
)
print(f"Added URL with ID: {url.id}")
```

#### Get All URLs

```python
# Get all active URLs
urls = db_manager.get_urls()

# Get all URLs (including inactive)
urls = db_manager.get_urls(active_only=False)

# Filter by content type
youtube_urls = db_manager.get_urls(content_type="youtube")
```

#### Get URL by ID

```python
url = db_manager.get_url_by_id(1)
if url:
    print(f"Title: {url.title}")
    print(f"URL: {url.url}")
```

#### Search URLs

```python
results = db_manager.search_urls("amazon fire tv")
for url in results:
    print(f"{url.title}: {url.url}")
```

#### Update URL

```python
updated_url = db_manager.update_url(
    url_id=1,
    title="Updated Title",
    keywords="new, keywords"
)
```

#### Delete URL

```python
success = db_manager.delete_url(1)
if success:
    print("URL deleted successfully")
```

#### Get Relevant URLs for Product

```python
# Get URLs relevant to a product (used by crew)
relevant_urls = db_manager.get_relevant_urls_for_product(
    product_name="Amazon Fire TV 65 inch",
    limit=3
)
```

---

## Database Location

The URL database is stored at:
```
src/content_urls.db
```

This is a SQLite database file.

---

## Setup

### Initialize Database

The database is automatically created when you first import the database manager. To manually set it up:

```bash
python setup.py --databases-only
```

### Add Sample URLs

```bash
python setup.py --sample-urls
```

This adds sample YouTube URLs for testing.

---

## Best Practices

### 1. Use Descriptive Titles

✅ Good: "Amazon Fire TV 65\" Review - TechRadar"
❌ Bad: "Video 1"

### 2. Add Relevant Keywords

✅ Good: "amazon, fire tv, 65 inch, 4k, review, mini-led"
❌ Bad: "tv"

**Note:** Keywords are automatically normalized (lowercase, trimmed)

### 3. Specify Content Type

Always select the appropriate content type. Only three values are accepted
(enforced by `validate_content_type()`):
- **youtube** - YouTube videos
- **social** - Social media posts/profiles
- **other** - Anything else (default)

### 4. Add Descriptions

Descriptions help with searching and understanding the content:

✅ Good: "Comprehensive review covering picture quality, smart features, and value for money"
❌ Bad: "Review"

### 5. Keep URLs Active

Only set `is_active=False` for URLs you want to keep but not use in research.

---

## Advanced Features

### Keyword Normalization

Keywords are automatically normalized:
- Converted to lowercase
- Extra spaces removed
- Commas properly formatted

**Input:** `"Amazon,  FIRE TV  , Review"`
**Stored:** `"amazon, fire tv, review"`

### Search Algorithm

The search function:
- Searches title, keywords, and description
- Case-insensitive
- Uses SQL LIKE with wildcards
- Returns only active URLs by default

### Product Matching

When the crew runs, it automatically finds relevant URLs by:
1. Splitting product name into keywords
2. Searching for each keyword in title, keywords, description
3. Removing duplicates
4. Returning top matches (default: 3)

---

## Troubleshooting

### "Database not found"

**Solution:**
```bash
python setup.py --databases-only
```

### "No URLs found"

**Solution:**
```bash
# Add sample URLs
python setup.py --sample-urls

# Or add manually via GUI
uv run gui
```

### "URL already exists"

The system allows duplicate URLs. If you want to avoid duplicates, search first:

```python
existing = db_manager.search_urls("exact-url-here")
if not existing:
    db_manager.add_url(...)
```

### GUI not showing URLs

1. Click "Refresh" button
2. Check filter settings (content type)
3. Verify database exists: `ls src/content_urls.db`

---

## Database Schema

```sql
CREATE TABLE content_urls (
    id INTEGER PRIMARY KEY,
    url VARCHAR(500) NOT NULL UNIQUE,
    title VARCHAR(200) NOT NULL,
    keywords TEXT,
    content_type VARCHAR(50) NOT NULL,  -- 'youtube', 'social', or 'other'
    description TEXT,
    is_active BOOLEAN DEFAULT 1,
    created_at DATETIME,
    updated_at DATETIME
);
```

---

## API Reference

### DatabaseManager Methods

```python
class DatabaseManager(BaseDBManager[ContentURL]):
    def add_url(url, title, keywords=None, content_type="other", description=None, is_active=None) -> ContentURL
    def get_urls(content_type=None, active_only=True) -> List[ContentURL]
    def get_url_by_id(url_id: int) -> Optional[ContentURL]
    def update_url(url_id: int, **kwargs) -> Optional[ContentURL]
    def delete_url(url_id: int) -> bool
    def search_urls(search_term: str) -> List[ContentURL]
    def get_relevant_urls_for_product(product_name: str, limit=3) -> List[ContentURL]
```

---

## Integration with Crew

The crew automatically uses stored URLs during research:

1. **Research agents** query the database for relevant URLs
2. **Matching algorithm** finds URLs related to the product
3. **Top matches** are used as research sources
4. **Content** is incorporated into the final report

**Example workflow:**
```
Product: "Amazon Fire TV 65 inch"
   ↓
Search database for: "amazon", "fire", "tv", "65", "inch"
   ↓
Find matching URLs (e.g., reviews, comparisons)
   ↓
Use URLs as research sources
   ↓
Generate comprehensive report
```

---

## Export/Import

### Export URLs to JSON

```python
import json
from youtube_product_crew.database import db_manager

urls = db_manager.get_urls(active_only=False)
data = [
    {
        'url': url.url,
        'title': url.title,
        'keywords': url.keywords,
        'content_type': url.content_type,
        'description': url.description
    }
    for url in urls
]

with open('urls_export.json', 'w') as f:
    json.dump(data, f, indent=2)
```

### Import URLs from JSON

```python
import json
from youtube_product_crew.database import db_manager

with open('urls_export.json', 'r') as f:
    data = json.load(f)

for item in data:
    db_manager.add_url(**item)
```

---

## Summary

- ✅ Store YouTube and other content URLs
- ✅ Organize with keywords and descriptions
- ✅ Search and filter easily
- ✅ Automatic integration with crew research
- ✅ GUI and programmatic access
- ✅ Automatic keyword normalization
- ✅ Active/inactive status management

For more information, see:
- `SETUP_GUIDE.md` - Initial setup instructions
- `AFFILIATE_LINK_MANAGEMENT.md` - Managing affiliate links
- `GUI_GUIDE.md` - Complete GUI documentation

