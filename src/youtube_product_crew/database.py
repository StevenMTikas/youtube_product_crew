"""
Database models and utilities for YouTube Product Crew URL management.
"""

# Standard library imports
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import List, Optional

# Third-party imports
from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text
from sqlalchemy.exc import SQLAlchemyError

# Local application imports
from .base_database import Base, BaseDBManager
from .constants import CONTENT_TYPE_OTHER, DEFAULT_DB_NAME


class ContentURL(Base):
    """
    SQLAlchemy model for storing URLs and associated metadata.
    
    Represents a content URL (YouTube video, social media post, or other content)
    with metadata including title, keywords, description, and content type.
    Used by the YouTube Product Crew to find relevant URLs for product descriptions.
    
    Attributes:
        id: Primary key, unique integer identifier for the URL record.
        url: The actual URL string. Must be unique and non-empty. Maximum length 500 characters.
        title: Title of the content. Required, maximum length 200 characters.
        keywords: Comma-separated keywords for the content. Optional, used for searching
            and matching against product names. Stored as Text (unlimited length).
        content_type: Type of content. Required, must be one of: 'youtube', 'social', or 'other'.
            Used to categorize and filter URLs.
        description: Optional description of the content. Stored as Text (unlimited length).
        is_active: Boolean flag indicating whether the URL is currently active.
            Defaults to True. Inactive URLs are typically hidden from searches.
        created_at: Timestamp of when the record was created. Automatically set on creation.
        updated_at: Timestamp of when the record was last updated. Automatically updated
            on modification.
    """

    __tablename__ = "content_urls"

    id = Column(Integer, primary_key=True)
    url = Column(String(500), nullable=False, unique=True)
    title = Column(String(200), nullable=False)
    keywords = Column(Text, nullable=True)  # Comma-separated keywords
    content_type = Column(String(50), nullable=False)  # 'youtube', 'social', 'other'
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(UTC))
    updated_at = Column(DateTime, default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC))

    def __init__(self, **kwargs) -> None:
        """
        Initialize a ContentURL instance with default values.
        
        Sets is_active to True by default if not provided, ensuring consistent
        behavior when creating instances directly (outside of database sessions).
        
        Args:
            **kwargs: Field values for the content URL.
        """
        # Set default value for is_active if not provided
        if "is_active" not in kwargs:
            kwargs["is_active"] = True
        
        super().__init__(**kwargs)

    def __repr__(self) -> str:
        """
        Return string representation of the ContentURL instance.
        
        Returns:
            String representation showing ID, title, and truncated URL.
        """
        return f"<ContentURL(id={self.id}, title='{self.title}', url='{self.url[:50]}...')>"


class DatabaseManager(BaseDBManager[ContentURL]):
    """Database manager for URL content operations."""

    def __init__(self, database_url: Optional[str] = None) -> None:
        """
        Initialize the database manager for URL content operations.
        
        If no database URL is provided, creates a SQLite database in the
        project root directory using the default database name.
        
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
            # Use project root for database location to ensure database persists
            # across different working directories and is easily accessible
            db_path = Path(__file__).parent.parent / DEFAULT_DB_NAME
            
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

        super().__init__(database_url, ContentURL)

    def add_url(
        self,
        url: str,
        title: str,
        keywords: Optional[str] = None,
        content_type: str = CONTENT_TYPE_OTHER,
        description: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> ContentURL:
        """Add a new URL to the database."""
        kwargs = {
            "url": url,
            "title": title,
            "keywords": keywords,
            "content_type": content_type,
            "description": description,
        }
        if is_active is not None:
            kwargs["is_active"] = is_active
        return self.add(**kwargs)

    def get_urls(self, content_type: Optional[str] = None, active_only: bool = True) -> List[ContentURL]:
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
        return self.search(search_term, ["title", "keywords", "description"])

    def get_relevant_urls_for_product(self, product_name: str, limit: int = 3) -> List[ContentURL]:
        """
        Get relevant URLs for a product based on keyword matching.
        
        Args:
            product_name: Name of the product to search for.
            limit: Maximum number of URLs to return.
            
        Returns:
            List of ContentURL objects matching the product keywords.
            
        Raises:
            SQLAlchemyError: When a database query fails.
            ValueError: When product_name is empty or invalid.
        """
        from .logging_config import get_logger
        
        logger = get_logger(__name__)
        
        if not product_name or not product_name.strip():
            logger.error("Product name is empty or invalid for URL search")
            raise ValueError("Product name cannot be empty")
        
        try:
            with self.get_session() as session:
                try:
                    # Extract keywords from product name to enable flexible matching
                    # against URL titles, keywords, and descriptions
                    product_keywords = product_name.lower().split()

                    # Search across multiple fields to find URLs matching any product keyword,
                    # allowing flexible matching even if product name doesn't exactly match
                    matching_urls = []
                    for keyword in product_keywords:
                        search_pattern = f"%{keyword}%"
                        matches = (
                            session.query(ContentURL)
                            .filter(
                                (ContentURL.title.ilike(search_pattern))
                                | (ContentURL.keywords.ilike(search_pattern))
                                | (ContentURL.description.ilike(search_pattern))
                            )
                            .filter(ContentURL.is_active == True)
                            .all()
                        )
                        matching_urls.extend(matches)

                    # Remove duplicates by ID and limit results to prevent overwhelming
                    # the description writer with too many URLs
                    unique_urls = list({url.id: url for url in matching_urls}.values())
                    result = unique_urls[:limit]

                    # Expunge objects to make them usable after session closes, preventing
                    # DetachedInstanceError when accessing attributes outside the session
                    for obj in result:
                        session.expunge(obj)

                    return result
                except SQLAlchemyError as e:
                    logger.error(f"SQLAlchemy error while searching URLs for product '{product_name}': {e}")
                    session.rollback()
                    raise SQLAlchemyError(f"Database error while searching URLs: {e}") from e
        except SQLAlchemyError:
            # Re-raise SQLAlchemy errors
            raise
        except Exception as e:
            logger.error(f"Unexpected error while searching URLs for product '{product_name}': {e}")
            raise SQLAlchemyError(f"Unexpected database error: {e}") from e


# Global database manager instance
db_manager = DatabaseManager()
