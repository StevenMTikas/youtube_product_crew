#!/usr/bin/env python
"""
Unified setup script for YouTube Product Crew.
Handles database setup and sample data population.
"""

import os
import sys
import argparse

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from youtube_product_crew.logging_config import get_logger

logger = get_logger(__name__)


def setup_databases():
    """Initialize both databases and create tables."""
    logger.info("🔧 Setting up YouTube Product Crew databases...")

    try:
        from youtube_product_crew.database import db_manager
        from youtube_product_crew.affiliate_database import affiliate_db_manager

        # Initialize database managers (this creates tables if they don't exist)
        content_db = db_manager
        affiliate_db = affiliate_db_manager

        # Test database connections
        with content_db.get_session() as session:
            pass

        with affiliate_db.get_session() as session:
            pass

        logger.info("✅ Database setup completed successfully!")
        logger.info("📁 Database files:")
        logger.info("   • content_urls.db - Content URL database")
        logger.info("   • affiliate_links.db - Affiliate links database")

        return True

    except Exception as e:
        logger.error(f"Error setting up databases: {e}")
        return False


def add_sample_urls():
    """Add sample URLs to the database."""
    logger.info("📝 Adding sample URLs to the database...")

    try:
        from youtube_product_crew.database import db_manager

        # Sample URLs for testing
        sample_urls = [
            {
                "url": "https://youtube.com/watch?v=techreview123",
                "title": "Best Tech Reviews Channel",
                "keywords": "tech, review, gadgets, electronics",
                "content_type": "youtube",
                "description": "Channel featuring in-depth tech reviews and gadget comparisons",
            },
            {
                "url": "https://twitter.com/techguru",
                "title": "Tech Guru Twitter",
                "keywords": "tech news, updates, social media",
                "content_type": "social",
                "description": "Follow for latest tech news and updates",
            },
            {
                "url": "https://youtube.com/watch?v=unboxing456",
                "title": "Product Unboxing Channel",
                "keywords": "unboxing, first look, new products",
                "content_type": "youtube",
                "description": "First looks and unboxing videos for new tech products",
            },
            {
                "url": "https://instagram.com/techlifestyle",
                "title": "Tech Lifestyle Instagram",
                "keywords": "lifestyle, tech, photography, social",
                "content_type": "social",
                "description": "Tech lifestyle content and product photography",
            },
            {
                "url": "https://youtube.com/watch?v=tutorial789",
                "title": "Tech Tutorial Channel",
                "keywords": "tutorial, how-to, guide, learning",
                "content_type": "youtube",
                "description": "Step-by-step tutorials for tech products and software",
            },
        ]

        added_count = 0
        for url_data in sample_urls:
            try:
                db_manager.add_url(**url_data)
                logger.info(f"✅ Added: {url_data['title']}")
                added_count += 1
            except Exception as e:
                logger.warning(f"Skipped {url_data['title']}: {e}")

        logger.info(f"🎉 Successfully added {added_count} sample URLs!")
        return True

    except Exception as e:
        logger.error(f"Error adding sample URLs: {e}")
        return False


def add_sample_affiliate_links():
    """Add sample affiliate links to the database."""
    logger.info("📝 Adding sample affiliate links to the database...")

    try:
        from youtube_product_crew.affiliate_database import affiliate_db_manager

        # Sample affiliate links for testing
        sample_affiliate_links = [
            {
                "product_name": 'Amazon Fire TV 65" Omni Mini-LED Series',
                "affiliate_url": "https://amazon.com/dp/B0C8JQZ123?tag=affiliate-20",
                "product_description": "65-inch 4K Mini-LED smart TV with Alexa built-in",
                "category": "Electronics",
            },
            {
                "product_name": "iPhone 15 Pro Max",
                "affiliate_url": "https://apple.com/iphone-15-pro-max?ref=affiliate",
                "product_description": "Latest iPhone with titanium design and advanced camera system",
                "category": "Electronics",
            },
            {
                "product_name": "Dyson V15 Detect Cordless Vacuum",
                "affiliate_url": "https://dyson.com/v15-detect?affiliate=123",
                "product_description": "High-performance cordless vacuum with laser dust detection",
                "category": "Home",
            },
            {
                "product_name": "Sony WH-1000XM5 Headphones",
                "affiliate_url": "https://sony.com/wh-1000xm5?ref=affiliate",
                "product_description": "Industry-leading noise canceling wireless headphones",
                "category": "Electronics",
            },
            {
                "product_name": "Nintendo Switch OLED",
                "affiliate_url": "https://nintendo.com/switch-oled?affiliate=456",
                "product_description": "Gaming console with vibrant OLED screen",
                "category": "Gaming",
            },
        ]

        added_count = 0
        for link_data in sample_affiliate_links:
            try:
                affiliate_db_manager.add_affiliate_link(**link_data)
                logger.info(f"✅ Added: {link_data['product_name']}")
                added_count += 1
            except Exception as e:
                logger.warning(f"Skipped {link_data['product_name']}: {e}")

        logger.info(f"🎉 Successfully added {added_count} sample affiliate links!")
        return True

    except Exception as e:
        logger.error(f"Error adding sample affiliate links: {e}")
        return False


def main():
    """Main setup function with CLI arguments."""
    parser = argparse.ArgumentParser(
        description="Setup YouTube Product Crew databases and sample data"
    )
    parser.add_argument(
        "--databases-only",
        action="store_true",
        help="Only setup databases without adding sample data",
    )
    parser.add_argument(
        "--sample-urls", action="store_true", help="Add sample URLs to the database"
    )
    parser.add_argument(
        "--sample-affiliates",
        action="store_true",
        help="Add sample affiliate links to the database",
    )
    parser.add_argument(
        "--all", action="store_true", help="Setup databases and add all sample data (default)"
    )

    args = parser.parse_args()

    # Default to --all if no specific flags are set
    if not any([args.databases_only, args.sample_urls, args.sample_affiliates, args.all]):
        args.all = True

    success = True

    # Always setup databases first
    if not setup_databases():
        success = False
        sys.exit(1)

    # Add sample data based on flags
    if args.all or args.sample_urls:
        if not add_sample_urls():
            success = False

    if args.all or args.sample_affiliates:
        if not add_sample_affiliate_links():
            success = False

    if success:
        logger.info("🚀 Setup complete! You can now:")
        logger.info("   • Run the GUI: uv run gui")
        logger.info("   • Run the crew: uv run youtube_product_crew")
    else:
        logger.warning("Setup completed with some errors")
        sys.exit(1)


if __name__ == "__main__":
    main()
