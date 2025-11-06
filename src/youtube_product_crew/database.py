"""
Database models and utilities for YouTube Product Crew URL management.
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from datetime import datetime
from typing import List
import os

from .base_database import Base, BaseDBManager


class ContentURL(Base):
    """Model for storing URLs and associated metadata."""
    __tablename__ = 'content_urls'

    id = Column(Integer, primary_key=True)
    url = Column(String(500), nullable=False, unique=True)
    title = Column(String(200), nullable=False)
    keywords = Column(Text, nullable=True)  # Comma-separated keywords
    content_type = Column(String(50), nullable=False)  # 'youtube', 'social', 'other'
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<ContentURL(id={self.id}, title='{self.title}', url='{self.url[:50]}...')>"

class DatabaseManager(BaseDBManager[ContentURL]):
    """Database manager for URL content operations."""

    def __init__(self, database_url: str = None):
        if database_url is None:
            # Default to SQLite database in the project root
            db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'content_urls.db')
            database_url = f"sqlite:///{db_path}"

        super().__init__(database_url, ContentURL)

    def add_url(self, url: str, title: str, keywords: str = None,
                content_type: str = 'other', description: str = None) -> ContentURL:
        """Add a new URL to the database."""
        return self.add(
            url=url,
            title=title,
            keywords=keywords,
            content_type=content_type,
            description=description
        )

    def get_urls(self, content_type: str = None, active_only: bool = True) -> List[ContentURL]:
        """Get URLs from the database."""
        return self.get_all(active_only=active_only, content_type=content_type)

    def get_url_by_id(self, url_id: int) -> ContentURL:
        """Get a specific URL by ID."""
        return self.get_by_id(url_id)

    def update_url(self, url_id: int, **kwargs) -> ContentURL:
        """Update a URL in the database."""
        return self.update(url_id, **kwargs)

    def delete_url(self, url_id: int) -> bool:
        """Delete a URL from the database."""
        return self.delete(url_id)

    def search_urls(self, search_term: str) -> List[ContentURL]:
        """Search URLs by title, keywords, or description."""
        return self.search(search_term, ['title', 'keywords', 'description'])

    def get_relevant_urls_for_product(self, product_name: str, limit: int = 3) -> List[ContentURL]:
        """Get relevant URLs for a product based on keyword matching."""
        with self.get_session() as session:
            # Split product name into keywords
            product_keywords = product_name.lower().split()

            # Find URLs that match any of the product keywords
            matching_urls = []
            for keyword in product_keywords:
                search_pattern = f"%{keyword}%"
                matches = session.query(ContentURL).filter(
                    (ContentURL.title.ilike(search_pattern)) |
                    (ContentURL.keywords.ilike(search_pattern)) |
                    (ContentURL.description.ilike(search_pattern))
                ).filter(ContentURL.is_active == True).all()
                matching_urls.extend(matches)

            # Remove duplicates and return top matches
            unique_urls = list({url.id: url for url in matching_urls}.values())
            result = unique_urls[:limit]

            # Expunge objects from session
            for obj in result:
                session.expunge(obj)

            return result


# Global database manager instance
db_manager = DatabaseManager()
