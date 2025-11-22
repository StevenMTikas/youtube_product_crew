"""
Database models and utilities for affiliate links management.
"""

# Standard library imports
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Third-party imports
from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text

# Local application imports
from .base_database import Base, BaseDBManager
from .constants import AFFILIATE_DB_NAME


class AffiliateLink(Base):
    """
    SQLAlchemy model for storing affiliate links and product information.
    
    Represents an affiliate link associated with a product, including product details
    and categorization. Used by the YouTube Product Crew to automatically include
    affiliate links in generated YouTube descriptions.
    
    Attributes:
        id: Primary key, unique integer identifier for the affiliate link record.
        product_name: Name of the product. Required, maximum length 200 characters.
            Used for searching and matching against product names in crew execution.
        affiliate_url: The affiliate URL for the product. Required, maximum length
            500 characters. This is the URL that will be included in YouTube descriptions.
        product_description: Optional description of the product. Stored as Text
            (unlimited length). Provides context about the product for the description writer.
        category: Optional category for the product (e.g., "Electronics", "Home", "Tech").
            Maximum length 100 characters. Used for organization and filtering.
        is_active: Boolean flag indicating whether the affiliate link is currently active.
            Defaults to True. Inactive links are typically hidden from searches.
        created_at: Timestamp of when the record was created. Automatically set on creation.
        updated_at: Timestamp of when the record was last updated. Automatically updated
            on modification.
    """

    __tablename__ = "affiliate_links"

    id = Column(Integer, primary_key=True)
    product_name = Column(String(200), nullable=False)
    affiliate_url = Column(String(500), nullable=False)
    product_description = Column(Text, nullable=True)
    category = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(UTC))
    updated_at = Column(DateTime, default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC))

    def __init__(self, **kwargs: Any) -> None:
        """
        Initialize an AffiliateLink instance with default values.
        
        Sets is_active to True by default if not provided, ensuring consistent
        behavior when creating instances directly (outside of database sessions).
        
        Args:
            **kwargs: Field values for the affiliate link.
        """
        # Set default value for is_active if not provided
        if "is_active" not in kwargs:
            kwargs["is_active"] = True
        
        # Set default timestamps if not provided
        if "created_at" not in kwargs:
            kwargs["created_at"] = datetime.now(UTC)
        if "updated_at" not in kwargs:
            kwargs["updated_at"] = datetime.now(UTC)
        
        super().__init__(**kwargs)

    def __repr__(self) -> str:
        """
        Return string representation of the AffiliateLink instance.
        
        Returns:
            String representation showing ID, product name, and truncated URL.
        """
        return f"<AffiliateLink(id={self.id}, product='{self.product_name}', url='{self.affiliate_url[:50]}...')>"


class AffiliateDatabaseManager(BaseDBManager[AffiliateLink]):
    """Database manager for affiliate link operations."""

    def __init__(self, database_url: Optional[str] = None) -> None:
        """
        Initialize the database manager for affiliate link operations.
        
        If no database URL is provided, creates a SQLite database in the
        project root directory using the default affiliate database name.
        
        Args:
            database_url: Optional SQLAlchemy database URL. If None, defaults
                to a SQLite database at the project root.
                
        Raises:
            PermissionError: When the database directory is not writable.
            OSError: When there's an operating system error accessing the database path.
        """
        from .logging_config import get_logger
        
        logger = get_logger(__name__)
        
        if database_url is None:
            # Default to SQLite database in the project root
            db_path = Path(__file__).parent.parent / AFFILIATE_DB_NAME
            
            # Validate parent directory exists and is writable
            parent_dir = db_path.parent
            try:
                if not parent_dir.exists():
                    logger.warning(f"Database parent directory does not exist: {parent_dir}")
                    logger.info(f"Attempting to create directory: {parent_dir}")
                    parent_dir.mkdir(parents=True, exist_ok=True)
                
                # Check if parent directory is writable
                if not os.access(parent_dir, os.W_OK):
                    error_msg = f"Database parent directory is not writable: {parent_dir}"
                    logger.error(error_msg)
                    raise PermissionError(error_msg)
                
                logger.debug(f"Database will be created at: {db_path}")
            except PermissionError:
                # Re-raise permission errors
                raise
            except OSError as e:
                error_msg = f"OS error accessing database directory '{parent_dir}': {e}"
                logger.error(error_msg)
                raise OSError(error_msg) from e
            
            database_url = f"sqlite:///{db_path}"

        super().__init__(database_url, AffiliateLink)

    def add_affiliate_link(
        self,
        product_name: str,
        affiliate_url: str,
        product_description: Optional[str] = None,
        category: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> AffiliateLink:
        """
        Add a new affiliate link to the database.
        
        Args:
            product_name: Name of the product. Required.
            affiliate_url: The affiliate URL for the product. Required.
            product_description: Optional description of the product.
            category: Optional category for the product.
            is_active: Optional flag indicating whether the link is active.
                Defaults to True if not provided.
                
        Returns:
            The newly created AffiliateLink instance.
        """
        kwargs: Dict[str, Any] = {
            "product_name": product_name.strip(),
            "affiliate_url": affiliate_url.strip(),
        }
        
        if product_description is not None:
            kwargs["product_description"] = product_description.strip()
        if category is not None:
            kwargs["category"] = category.strip()
        if is_active is not None:
            kwargs["is_active"] = is_active
        
        return self.add(**kwargs)

    def get_affiliate_links(self, active_only: bool = True) -> List[AffiliateLink]:
        """Get affiliate links from the database."""
        return self.get_all(active_only=active_only)

    def get_affiliate_link_by_id(self, link_id: int) -> Optional[AffiliateLink]:
        """Get a specific affiliate link by ID."""
        return self.get_by_id(link_id)

    def update_affiliate_link(self, link_id: int, **kwargs: Any) -> Optional[AffiliateLink]:
        """Update an affiliate link in the database."""
        return self.update(link_id, **kwargs)

    def delete_affiliate_link(self, link_id: int) -> bool:
        """Delete an affiliate link from the database."""
        return self.delete(link_id)

    def search_affiliate_links(self, search_term: str) -> List[AffiliateLink]:
        """Search affiliate links by product name, description, or category."""
        return self.search(search_term, ["product_name", "product_description", "category"])

    def get_affiliate_link_by_product(self, product_name: str) -> Optional[AffiliateLink]:
        """Get affiliate link for a specific product."""
        with self.get_session() as session:
            result = (
                session.query(AffiliateLink)
                .filter(AffiliateLink.product_name.ilike(f"%{product_name}%"))
                .filter(AffiliateLink.is_active == True)
                .first()
            )

            if result:
                session.expunge(result)

            return result


# Global affiliate database manager instance
affiliate_db_manager = AffiliateDatabaseManager()
