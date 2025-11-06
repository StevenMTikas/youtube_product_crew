"""
Database models and utilities for affiliate links management.
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from datetime import datetime
from typing import List, Optional
import os

from .base_database import Base, BaseDBManager


class AffiliateLink(Base):
    """Model for storing affiliate links."""
    __tablename__ = 'affiliate_links'

    id = Column(Integer, primary_key=True)
    product_name = Column(String(200), nullable=False)
    affiliate_url = Column(String(500), nullable=False)
    product_description = Column(Text, nullable=True)
    category = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<AffiliateLink(id={self.id}, product='{self.product_name}', url='{self.affiliate_url[:50]}...')>"

class AffiliateDatabaseManager(BaseDBManager[AffiliateLink]):
    """Database manager for affiliate link operations."""

    def __init__(self, database_url: str = None):
        if database_url is None:
            # Default to SQLite database in the project root
            db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'affiliate_links.db')
            database_url = f"sqlite:///{db_path}"

        super().__init__(database_url, AffiliateLink)

    def add_affiliate_link(self, product_name: str, affiliate_url: str,
                          product_description: str = None, category: str = None) -> AffiliateLink:
        """Add a new affiliate link to the database."""
        return self.add(
            product_name=product_name.strip(),
            affiliate_url=affiliate_url.strip(),
            product_description=product_description.strip() if product_description else None,
            category=category.strip() if category else None
        )

    def get_affiliate_links(self, active_only: bool = True) -> List[AffiliateLink]:
        """Get affiliate links from the database."""
        return self.get_all(active_only=active_only)

    def get_affiliate_link_by_id(self, link_id: int) -> Optional[AffiliateLink]:
        """Get a specific affiliate link by ID."""
        return self.get_by_id(link_id)

    def update_affiliate_link(self, link_id: int, **kwargs) -> Optional[AffiliateLink]:
        """Update an affiliate link in the database."""
        return self.update(link_id, **kwargs)

    def delete_affiliate_link(self, link_id: int) -> bool:
        """Delete an affiliate link from the database."""
        return self.delete(link_id)

    def search_affiliate_links(self, search_term: str) -> List[AffiliateLink]:
        """Search affiliate links by product name, description, or category."""
        return self.search(search_term, ['product_name', 'product_description', 'category'])

    def get_affiliate_link_by_product(self, product_name: str) -> Optional[AffiliateLink]:
        """Get affiliate link for a specific product."""
        with self.get_session() as session:
            result = session.query(AffiliateLink).filter(
                AffiliateLink.product_name.ilike(f"%{product_name}%")
            ).filter(AffiliateLink.is_active == True).first()

            if result:
                session.expunge(result)

            return result


# Global affiliate database manager instance
affiliate_db_manager = AffiliateDatabaseManager()
