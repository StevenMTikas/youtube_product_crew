"""
Base database manager with generic CRUD operations.
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
from typing import List, Optional, Type, TypeVar, Generic
from contextlib import contextmanager
import os

Base = declarative_base()

T = TypeVar('T')


class BaseDBManager(Generic[T]):
    """Generic database manager with CRUD operations."""
    
    def __init__(self, database_url: str, model_class: Type[T]):
        """
        Initialize the database manager.
        
        Args:
            database_url: SQLAlchemy database URL
            model_class: The SQLAlchemy model class to manage
        """
        self.engine = create_engine(database_url, echo=False)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self.model_class = model_class
        
        # Create tables
        Base.metadata.create_all(bind=self.engine)
    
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
    
    def add(self, **kwargs) -> T:
        """Add a new record to the database."""
        with self.get_session() as session:
            record = self.model_class(**kwargs)
            session.add(record)
            session.flush()
            session.refresh(record)
            session.expunge(record)
            return record
    
    def get_all(self, active_only: bool = True, **filters) -> List[T]:
        """Get all records from the database with optional filters."""
        with self.get_session() as session:
            query = session.query(self.model_class)

            # Apply filters
            for key, value in filters.items():
                if value is not None and hasattr(self.model_class, key):
                    query = query.filter(getattr(self.model_class, key) == value)

            # Apply active filter if model has is_active attribute
            if active_only and hasattr(self.model_class, 'is_active'):
                query = query.filter(self.model_class.is_active == True)

            # Order by created_at if available
            if hasattr(self.model_class, 'created_at'):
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
            result = session.query(self.model_class).filter(
                self.model_class.id == record_id
            ).first()
            if result:
                session.expunge(result)
            return result
    
    def update(self, record_id: int, **kwargs) -> Optional[T]:
        """Update a record in the database."""
        with self.get_session() as session:
            record = session.query(self.model_class).filter(
                self.model_class.id == record_id
            ).first()

            if record:
                for key, value in kwargs.items():
                    if value is not None and hasattr(record, key):
                        setattr(record, key, value)

                # Update timestamp if available
                if hasattr(record, 'updated_at'):
                    record.updated_at = datetime.utcnow()

                session.flush()
                session.refresh(record)
                session.expunge(record)

            return record
    
    def delete(self, record_id: int) -> bool:
        """Delete a record from the database."""
        with self.get_session() as session:
            record = session.query(self.model_class).filter(
                self.model_class.id == record_id
            ).first()
            
            if record:
                session.delete(record)
                return True
            return False
    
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
            from sqlalchemy import or_
            query = query.filter(or_(*filters))

            # Only active records
            if hasattr(self.model_class, 'is_active'):
                query = query.filter(self.model_class.is_active == True)

            # Execute query and expunge objects
            results = query.all()
            for obj in results:
                session.expunge(obj)
            return results

