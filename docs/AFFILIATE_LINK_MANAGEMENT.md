# Affiliate Link Management Guide

## Overview

The YouTube Product Crew includes an affiliate link management system for storing and organizing product affiliate links that can be automatically included in YouTube video descriptions.

---

## Database Structure

### AffiliateLink Model

The system stores affiliate links with the following fields:

| Field | Type | Description | Required |
|-------|------|-------------|----------|
| `id` | Integer | Auto-generated unique ID | Auto |
| `product_name` | String | Name of the product | ✅ Yes |
| `affiliate_url` | String | The affiliate link URL | ✅ Yes |
| `product_description` | Text | Product description | No |
| `category` | String | Product category | No |
| `is_active` | Boolean | Active/inactive status | Auto (True) |
| `created_at` | DateTime | Creation timestamp | Auto |
| `updated_at` | DateTime | Last update timestamp | Auto |

---

## Managing Affiliate Links

### Via GUI (Recommended)

#### Launch the GUI

```bash
uv run gui
```

The GUI does **not** have a standalone "Add Affiliate Link" tab. A new affiliate link is
created as a side effect of running the crew: fill in the product name, affiliate URL,
and optional description/category in the "🎬 YouTube Product Crew Management System"
section and click "🚀 Run Product Crew & Add Affiliate Link" - the link is saved to the
database first, before the crew runs. See [GUI Guide](GUI_GUIDE.md) for that form.

The "💰 Manage Existing Affiliate Links" accordion provides tabs for viewing, updating,
and deleting links already in the database:

#### 1. View Affiliate Links

**Tab:** "📋 View Affiliate Links"

**Features:**
- Search box + "Search" button (searches product name, description, and category;
  case-insensitive) - there is no separate "Search Affiliate Links" tab, search lives
  in this tab
- "Refresh" button to reload all active links
- Export to JSON / Export to CSV buttons
- View all affiliate link details in table format

**Columns Displayed:**
- ID
- Product Name
- Affiliate URL
- Category
- Product Description
- Status (Active/Inactive)

**Example searches:**
- "fire tv" - Finds all Fire TV products
- "electronics" - Finds all electronics
- "amazon" - Finds all Amazon products

#### 2. Update Affiliate Link

**Tab:** "✏️ Update Affiliate Link"

**Steps:**
1. Enter the Link ID to update
2. Fill in fields you want to change
3. Leave fields blank to keep existing values
4. Click "Update Affiliate Link"

**Note:** Only non-empty fields will be updated

#### 3. Delete Affiliate Link

**Tab:** "🗑️ Delete Affiliate Link"

**Steps:**
1. Enter the Link ID to delete
2. Click "Delete Affiliate Link"

**Warning:** This permanently removes the link from the database

---

### Via Python Code

#### Import the Database Manager

```python
from youtube_product_crew.affiliate_database import affiliate_db_manager
```

#### Add an Affiliate Link

```python
link = affiliate_db_manager.add_affiliate_link(
    product_name="Amazon Fire TV 65 inch",
    affiliate_url="https://amzn.to/abc123",
    product_description="65-inch 4K Mini-LED Smart TV",
    category="Electronics"
)
print(f"Added affiliate link with ID: {link.id}")
```

#### Get All Affiliate Links

```python
# Get all active links
links = affiliate_db_manager.get_affiliate_links()

# Get all links (including inactive)
links = affiliate_db_manager.get_affiliate_links(active_only=False)
```

#### Get Link by ID

```python
link = affiliate_db_manager.get_affiliate_link_by_id(1)
if link:
    print(f"Product: {link.product_name}")
    print(f"URL: {link.affiliate_url}")
```

#### Search Affiliate Links

```python
results = affiliate_db_manager.search_affiliate_links("fire tv")
for link in results:
    print(f"{link.product_name}: {link.affiliate_url}")
```

#### Update Affiliate Link

```python
updated_link = affiliate_db_manager.update_affiliate_link(
    link_id=1,
    product_name="Updated Product Name",
    affiliate_url="https://amzn.to/new123"
)
```

#### Delete Affiliate Link

```python
success = affiliate_db_manager.delete_affiliate_link(1)
if success:
    print("Affiliate link deleted successfully")
```

#### Get Link by Product Name

```python
# Find affiliate link for a specific product
link = affiliate_db_manager.get_affiliate_link_by_product("Amazon Fire TV")
if link:
    print(f"Found: {link.affiliate_url}")
```

---

## Database Location

The affiliate link database is stored at:
```
src/affiliate_links.db
```

This is a SQLite database file.

---

## Setup

### Initialize Database

The database is automatically created when you first import the database manager. To manually set it up:

```bash
python setup.py --databases-only
```

### Add Sample Affiliate Links

```bash
python setup.py --sample-affiliates
```

This adds sample affiliate links for testing.

---

## Best Practices

### 1. Use Full Product Names

✅ Good: "Amazon Fire TV 65\" Omni Mini-LED Series"
❌ Bad: "TV"

### 2. Use Short, Trackable URLs

✅ Good: "https://amzn.to/abc123"
❌ Bad: "https://www.amazon.com/dp/B0ABCDEFGH?ref=..."

**Tip:** Use URL shorteners like:
- Amazon: amzn.to
- Bitly: bit.ly
- Your own domain

### 3. Add Product Descriptions

Descriptions help with searching and organization:

✅ Good: "65-inch 4K Mini-LED Smart TV with Alexa, Dolby Vision, and HDR10+"
❌ Bad: "TV"

### 4. Categorize Products

Use consistent categories:
- Electronics
- Home & Kitchen
- Sports & Outdoors
- Books
- Toys & Games
- etc.

### 5. Keep Links Active

Only set `is_active=False` for links you want to keep but not use.

---

## Integration with Crew

### Automatic Affiliate Link Insertion

When you run the crew with an affiliate link, it's automatically included in the YouTube description:

#### Via GUI

**Section:** "🎬 YouTube Product Crew Management System" (see [GUI Guide](GUI_GUIDE.md))

**Steps:**
1. Enter product name
2. Enter affiliate URL
3. (Optional) Add description and category
4. Click "🚀 Run Product Crew & Add Affiliate Link"

**What happens:**
1. Affiliate link is saved to database
2. Crew runs and generates content
3. Affiliate link is automatically added to description
4. All output files are generated

#### Programmatic

```python
from youtube_product_crew.crew import YoutubeProductCrew
from youtube_product_crew.affiliate_database import affiliate_db_manager

# Add affiliate link
link = affiliate_db_manager.add_affiliate_link(
    product_name="Amazon Fire TV 65 inch",
    affiliate_url="https://amzn.to/abc123"
)

# Run crew - product_name MUST be passed to the constructor, not just via
# kickoff(inputs=...), because description_task() reads self.product_name to
# decide whether to look up and inject the affiliate link
crew = YoutubeProductCrew(product_name="Amazon Fire TV 65 inch")
result = crew.crew().kickoff(inputs={
    'product_name': 'Amazon Fire TV 65 inch'
})
```

The affiliate link will be automatically included in the generated description.

---

## Advanced Features

### Product Name Matching

The system uses fuzzy matching to find affiliate links:

```python
# These will all match "Amazon Fire TV 65 inch Omni"
affiliate_db_manager.get_affiliate_link_by_product("Fire TV")
affiliate_db_manager.get_affiliate_link_by_product("Amazon Fire")
affiliate_db_manager.get_affiliate_link_by_product("65 inch")
```

**How it works:**
- Case-insensitive search
- Partial matching using SQL LIKE
- Returns first active match

### Bulk Operations

#### Add Multiple Links

```python
products = [
    {
        'product_name': 'Product 1',
        'affiliate_url': 'https://amzn.to/link1',
        'category': 'Electronics'
    },
    {
        'product_name': 'Product 2',
        'affiliate_url': 'https://amzn.to/link2',
        'category': 'Home'
    }
]

for product in products:
    affiliate_db_manager.add_affiliate_link(**product)
```

#### Deactivate Old Links

```python
# Get all links
links = affiliate_db_manager.get_affiliate_links(active_only=False)

# Deactivate links older than 6 months
from datetime import datetime, timedelta
six_months_ago = datetime.utcnow() - timedelta(days=180)

for link in links:
    if link.created_at < six_months_ago:
        affiliate_db_manager.update_affiliate_link(
            link_id=link.id,
            is_active=False
        )
```

---

## Troubleshooting

### "Database not found"

**Solution:**
```bash
python setup.py --databases-only
```

### "No affiliate links found"

**Solution:**
```bash
# Add sample links
python setup.py --sample-affiliates

# Or add manually via GUI
uv run gui
```

### "Link not found for product"

The `get_affiliate_link_by_product()` method uses partial matching. Make sure:
1. The product name contains keywords from the affiliate link
2. The link is active (`is_active=True`)

**Example:**
```python
# This will work
affiliate_db_manager.add_affiliate_link(
    product_name="Amazon Fire TV 65 inch",
    affiliate_url="https://amzn.to/abc123"
)

# All of these will find it:
affiliate_db_manager.get_affiliate_link_by_product("Fire TV")
affiliate_db_manager.get_affiliate_link_by_product("Amazon")
affiliate_db_manager.get_affiliate_link_by_product("65")
```

### GUI not showing links

1. Click "Refresh" button
2. Verify database exists: `ls src/affiliate_links.db`
3. Check if links are active

---

## Database Schema

```sql
CREATE TABLE affiliate_links (
    id INTEGER PRIMARY KEY,
    product_name VARCHAR(200) NOT NULL,
    affiliate_url VARCHAR(500) NOT NULL,
    product_description TEXT,
    category VARCHAR(100),
    is_active BOOLEAN DEFAULT 1,
    created_at DATETIME,
    updated_at DATETIME
);
```

---

## API Reference

### AffiliateDatabaseManager Methods

```python
class AffiliateDatabaseManager(BaseDBManager[AffiliateLink]):
    def add_affiliate_link(product_name, affiliate_url, product_description=None, category=None) -> AffiliateLink
    def get_affiliate_links(active_only=True) -> List[AffiliateLink]
    def get_affiliate_link_by_id(link_id: int) -> Optional[AffiliateLink]
    def update_affiliate_link(link_id: int, **kwargs) -> Optional[AffiliateLink]
    def delete_affiliate_link(link_id: int) -> bool
    def search_affiliate_links(search_term: str) -> List[AffiliateLink]
    def get_affiliate_link_by_product(product_name: str) -> Optional[AffiliateLink]
```

---

## Export/Import

### Export Links to JSON

```python
import json
from youtube_product_crew.affiliate_database import affiliate_db_manager

links = affiliate_db_manager.get_affiliate_links(active_only=False)
data = [
    {
        'product_name': link.product_name,
        'affiliate_url': link.affiliate_url,
        'product_description': link.product_description,
        'category': link.category
    }
    for link in links
]

with open('affiliate_links_export.json', 'w') as f:
    json.dump(data, f, indent=2)
```

### Import Links from JSON

```python
import json
from youtube_product_crew.affiliate_database import affiliate_db_manager

with open('affiliate_links_export.json', 'r') as f:
    data = json.load(f)

for item in data:
    affiliate_db_manager.add_affiliate_link(**item)
```

---

## Summary

- ✅ Store affiliate links for products
- ✅ Organize with descriptions and categories
- ✅ Search and filter easily
- ✅ Automatic integration with crew
- ✅ GUI and programmatic access
- ✅ Fuzzy product name matching
- ✅ Active/inactive status management

For more information, see:
- `SETUP_GUIDE.md` - Initial setup instructions
- `URL_MANAGEMENT.md` - Managing content URLs
- `GUI_GUIDE.md` - Complete GUI documentation

