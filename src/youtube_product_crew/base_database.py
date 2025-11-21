"""
Base database manager with generic CRUD operations.
"""

# Standard library imports
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Generic, List, Optional, Type, TypeVar

# Third-party imports
from sqlalchemy import create_engine, or_
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session, sessionmaker

# Local application imports
from .logging_config import get_logger

logger = get_logger(__name__)

Base = declarative_base()

T = TypeVar("T")


class BaseDBManager(Generic[T]):
    """Generic database manager with CRUD operations."""

    def __init__(self, database_url: str, model_class: Type[T]) -> None:
        """
        Initialize the database manager.

        Args:
            database_url: SQLAlchemy database URL
            model_class: The SQLAlchemy model class to manage
            
        Raises:
            ValueError: When database_url is invalid or empty.
            SQLAlchemyError: When database connection fails.
            PermissionError: When database file cannot be created due to permissions.
            OSError: When there's an operating system error accessing the database.
        """
        if not database_url or not database_url.strip():
            logger.error("Database URL is empty or invalid")
            raise ValueError("Database URL cannot be empty")
        
        try:
            self.engine = create_engine(database_url, echo=False)
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
            self.model_class: Type[T] = model_class
        except Exception as e:
            logger.error(f"Failed to create database engine with URL '{database_url[:50]}...': {e}")
            raise SQLAlchemyError(f"Failed to create database engine: {e}") from e

        # Create tables
        try:
            Base.metadata.create_all(bind=self.engine)
        except PermissionError as e:
            logger.error(f"Permission denied creating database tables: {e}")
            raise PermissionError(f"Cannot create database tables: permission denied") from e
        except OSError as e:
            logger.error(f"OS error creating database tables: {e}")
            raise OSError(f"Error creating database tables: {e}") from e
        except SQLAlchemyError as e:
            logger.error(f"SQLAlchemy error creating database tables: {e}")
            raise SQLAlchemyError(f"Database error creating tables: {e}") from e

    @contextmanager
    def get_session(self) -> Session:
        """Context manager for database sessions."""
        session = self.SessionLocal()
        try:
            yield session
        except Exception:
            session.rollback()
            raise
        else:
            session.commit()
        finally:
            session.close()

    def add(self, **kwargs: Any) -> T:
        """
        Add a new record to the database.
        
        Args:
            **kwargs: Field values for the new record.
            
        Returns:
            The newly created record instance.
            
        Raises:
            IntegrityError: When a database constraint is violated (e.g., unique constraint).
            SQLAlchemyError: When a database operation fails.
            ValueError: When invalid field values are provided.
        """
        try:
            with self.get_session() as session:
                try:
                    record = self.model_class(**kwargs)
                    session.add(record)
                    session.flush()
                    session.refresh(record)
                    session.expunge(record)
                    return record
                except IntegrityError as e:
                    logger.error(f"Database constraint violation while adding record: {e}")
                    session.rollback()
                    raise IntegrityError(f"Database constraint violation: {e.orig}") from e
                except SQLAlchemyError as e:
                    logger.error(f"SQLAlchemy error while adding record: {e}")
                    session.rollback()
                    raise SQLAlchemyError(f"Database error while adding record: {e}") from e
        except (IntegrityError, SQLAlchemyError):
            # Re-raise SQLAlchemy errors
            raise
        except ValueError as e:
            logger.error(f"Invalid field values provided for adding record: {e}")
            raise ValueError(f"Invalid field values: {e}") from e
        except Exception as e:
            logger.error(f"Unexpected error while adding record: {e}")
            raise SQLAlchemyError(f"Unexpected database error: {e}") from e

    def get_all(self, active_only: bool = True, **filters: Any) -> List[T]:
        """Get all records from the database with optional filters."""
        with self.get_session() as session:
            query = session.query(self.model_class)

            # Apply filters
            for key, value in filters.items():
                if value is not None and hasattr(self.model_class, key):
                    query = query.filter(getattr(self.model_class, key) == value)

            # Apply active filter if model has is_active attribute
            if active_only and hasattr(self.model_class, "is_active"):
                query = query.filter(self.model_class.is_active == True)

            # Order by created_at if available
            if hasattr(self.model_class, "created_at"):
                query = query.order_by(self.model_class.created_at.desc())

            # Execute query and expunge objects from session to make them detached
            # This allows them to be used after the session closes
            results = query.all()
            for obj in results:
                session.expunge(obj)
            return results

    def get_by_id(self, record_id: int) -> Optional[T]:
        """Get a specific record by ID."""
        with self.get_session() as session:
            result = (
                session.query(self.model_class).filter(self.model_class.id == record_id).first()
            )
            if result:
                session.expunge(result)
            return result

    def update(self, record_id: int, **kwargs: Any) -> Optional[T]:
        """
        Update a record in the database.
        
        Args:
            record_id: ID of the record to update.
            **kwargs: Field values to update.
            
        Returns:
            The updated record instance, or None if record not found.
            
        Raises:
            IntegrityError: When a database constraint is violated (e.g., unique constraint).
            SQLAlchemyError: When a database operation fails.
            ValueError: When invalid field values are provided.
        """
        try:
            with self.get_session() as session:
                try:
                    record = (
                        session.query(self.model_class).filter(self.model_class.id == record_id).first()
                    )

                    if record:
                        for key, value in kwargs.items():
                            if value is not None and hasattr(record, key):
                                setattr(record, key, value)

                        # Update timestamp if available
                        if hasattr(record, "updated_at"):
                            record.updated_at = datetime.utcnow()

                        session.flush()
                        session.refresh(record)
                        session.expunge(record)

                    return record
                except IntegrityError as e:
                    logger.error(f"Database constraint violation while updating record ID {record_id}: {e}")
                    session.rollback()
                    raise IntegrityError(f"Database constraint violation: {e.orig}") from e
                except SQLAlchemyError as e:
                    logger.error(f"SQLAlchemy error while updating record ID {record_id}: {e}")
                    session.rollback()
                    raise SQLAlchemyError(f"Database error while updating record: {e}") from e
        except (IntegrityError, SQLAlchemyError):
            # Re-raise SQLAlchemy errors
            raise
        except ValueError as e:
            logger.error(f"Invalid field values provided for updating record ID {record_id}: {e}")
            raise ValueError(f"Invalid field values: {e}") from e
        except Exception as e:
            logger.error(f"Unexpected error while updating record ID {record_id}: {e}")
            raise SQLAlchemyError(f"Unexpected database error: {e}") from e

    def delete(self, record_id: int) -> bool:
        """
        Delete a record from the database.
        
        Args:
            record_id: ID of the record to delete.
            
        Returns:
            True if record was deleted, False if record not found.
            
        Raises:
            IntegrityError: When a database constraint prevents deletion (e.g., foreign key constraint).
            SQLAlchemyError: When a database operation fails.
        """
        try:
            with self.get_session() as session:
                try:
                    record = (
                        session.query(self.model_class).filter(self.model_class.id == record_id).first()
                    )

                    if record:
                        session.delete(record)
                        return True
                    return False
                except IntegrityError as e:
                    logger.error(f"Database constraint violation while deleting record ID {record_id}: {e}")
                    session.rollback()
                    raise IntegrityError(f"Database constraint violation: cannot delete record: {e.orig}") from e
                except SQLAlchemyError as e:
                    logger.error(f"SQLAlchemy error while deleting record ID {record_id}: {e}")
                    session.rollback()
                    raise SQLAlchemyError(f"Database error while deleting record: {e}") from e
        except (IntegrityError, SQLAlchemyError):
            # Re-raise SQLAlchemy errors
            raise
        except Exception as e:
            logger.error(f"Unexpected error while deleting record ID {record_id}: {e}")
            raise SQLAlchemyError(f"Unexpected database error: {e}") from e

    def search(self, search_term: str, search_fields: List[str]) -> List[T]:
        """
        Search records by multiple fields.

        Args:
            search_term: The term to search for
            search_fields: List of field names to search in
        """
        with self.get_session() as session:
            search_pattern = f"%{search_term}%"
            filters = []

            for field in search_fields:
                if hasattr(self.model_class, field):
                    filters.append(getattr(self.model_class, field).ilike(search_pattern))

            if not filters:
                return []

            query = session.query(self.model_class)

            # Combine filters with OR
            query = query.filter(or_(*filters))

            # Only active records
            if hasattr(self.model_class, "is_active"):
                query = query.filter(self.model_class.is_active == True)

            # Execute query and expunge objects
            results = query.all()
            for obj in results:
                session.expunge(obj)
            return results
