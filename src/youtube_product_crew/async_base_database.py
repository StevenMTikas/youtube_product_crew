"""
Async base database manager.

Provides asynchronous CRUD helpers mirroring the synchronous BaseDBManager
so callers can opt into fully non-blocking database flows.
"""

# Standard library imports
from contextlib import asynccontextmanager
from typing import Any, Generic, List, Optional, Type, TypeVar

# Third-party imports
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# Local application imports
from .base_database import Base
from .logging_config import get_logger

logger = get_logger(__name__)

T = TypeVar("T")


class AsyncBaseDBManager(Generic[T]):
    """Async database manager with CRUD operations."""

    def __init__(self, database_url: str, model_class: Type[T]) -> None:
        """
        Initialize the asynchronous database manager.

        Args:
            database_url: SQLAlchemy database URL.
            model_class: SQLAlchemy declarative model managed by this instance.

        Raises:
            ValueError: If database_url is empty.
            SQLAlchemyError: When engine creation fails.
            PermissionError: If tables cannot be created due to permissions.
            OSError: If the database file cannot be accessed.
        """
        if not database_url or not database_url.strip():
            logger.error("Async database URL is empty or invalid")
            raise ValueError("Database URL cannot be empty")

        async_url = (
            database_url.replace("sqlite:///", "sqlite+aiosqlite:///")
            if database_url.startswith("sqlite")
            else database_url
        )

        try:
            self.engine = create_async_engine(async_url, echo=False)
            self.async_session_maker = async_sessionmaker(
                self.engine, class_=AsyncSession, expire_on_commit=False
            )
            self.model_class: Type[T] = model_class
        except Exception as exc:
            logger.error(f"Failed to create async engine for '{async_url}': {exc}")
            raise SQLAlchemyError(f"Failed to create async engine: {exc}") from exc

        try:
            Base.metadata.create_all(bind=self.engine.sync_engine)
        except PermissionError as exc:
            logger.error(f"Permission denied creating async tables: {exc}")
            raise
        except OSError as exc:
            logger.error(f"OS error creating async tables: {exc}")
            raise
        except SQLAlchemyError as exc:
            logger.error(f"SQLAlchemy error creating async tables: {exc}")
            raise

    @asynccontextmanager
    async def get_session(self) -> AsyncSession:
        """
        Async context manager for database sessions.

        Yields:
            AsyncSession: Active SQLAlchemy async session.
        """
        session = self.async_session_maker()
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

    async def add(self, **kwargs: Any) -> T:
        """
        Add a new record asynchronously.

        Args:
            **kwargs: Column values for the new record.

        Returns:
            Newly created model instance.

        Raises:
            IntegrityError: If database constraints are violated.
            SQLAlchemyError: For other database failures.
        """
        async with self.get_session() as session:
            try:
                record = self.model_class(**kwargs)
                session.add(record)
                await session.flush()
                await session.refresh(record)
                return record
            except IntegrityError as exc:
                logger.error(f"Constraint violation adding async record: {exc}")
                raise
            except SQLAlchemyError as exc:
                logger.error(f"SQLAlchemy error adding async record: {exc}")
                raise

    async def get_all(self, active_only: bool = True, **filters: Any) -> List[T]:
        """
        Get all records asynchronously with optional filters.

        Args:
            active_only: Whether to filter by is_active flag when available.
            **filters: Additional equality filters.

        Returns:
            List of matching model instances.
        """
        async with self.get_session() as session:
            stmt = select(self.model_class)

            for key, value in filters.items():
                if value is not None and hasattr(self.model_class, key):
                    stmt = stmt.where(getattr(self.model_class, key) == value)

            if active_only and hasattr(self.model_class, "is_active"):
                stmt = stmt.where(self.model_class.is_active == True)  # noqa: E712

            result = await session.execute(stmt)
            return list(result.scalars().all())

    async def get_by_id(self, record_id: int) -> Optional[T]:
        """
        Retrieve a record by primary key.

        Args:
            record_id: Primary key identifier.

        Returns:
            Matching record or None if not found.
        """
        async with self.get_session() as session:
            stmt = select(self.model_class).where(self.model_class.id == record_id)
            result = await session.execute(stmt)
            return result.scalars().first()

    async def update(self, record_id: int, **kwargs: Any) -> Optional[T]:
        """
        Update a record asynchronously.

        Args:
            record_id: Primary key identifier.
            **kwargs: Fields to update.

        Returns:
            Updated record or None if not found.

        Raises:
            IntegrityError: If database constraints are violated.
            SQLAlchemyError: For other database failures.
        """
        async with self.get_session() as session:
            try:
                stmt = select(self.model_class).where(self.model_class.id == record_id)
                result = await session.execute(stmt)
                record = result.scalars().first()

                if not record:
                    return None

                for key, value in kwargs.items():
                    if value is not None and hasattr(record, key):
                        setattr(record, key, value)

                await session.flush()
                await session.refresh(record)
                return record
            except IntegrityError as exc:
                logger.error(f"Constraint violation updating async record {record_id}: {exc}")
                raise
            except SQLAlchemyError as exc:
                logger.error(f"SQLAlchemy error updating async record {record_id}: {exc}")
                raise

    async def delete(self, record_id: int) -> bool:
        """
        Delete a record asynchronously.

        Args:
            record_id: Primary key identifier.

        Returns:
            True when the record was deleted, False otherwise.

        Raises:
            IntegrityError: If delete violates constraints.
            SQLAlchemyError: For other database failures.
        """
        async with self.get_session() as session:
            try:
                stmt = select(self.model_class).where(self.model_class.id == record_id)
                result = await session.execute(stmt)
                record = result.scalars().first()

                if not record:
                    return False

                await session.delete(record)
                return True
            except IntegrityError as exc:
                logger.error(f"Constraint violation deleting async record {record_id}: {exc}")
                raise
            except SQLAlchemyError as exc:
                logger.error(f"SQLAlchemy error deleting async record {record_id}: {exc}")
                raise

    async def search(self, search_term: str, search_fields: List[str]) -> List[T]:
        """
        Search across multiple text columns asynchronously.

        Args:
            search_term: Term to search for (case-insensitive).
            search_fields: List of field names to search.

        Returns:
            List of matching records.
        """
        async with self.get_session() as session:
            if not search_term or not search_fields:
                return []

            search_pattern = f"%{search_term}%"
            filters = [
                getattr(self.model_class, field).ilike(search_pattern)
                for field in search_fields
                if hasattr(self.model_class, field)
            ]

            if not filters:
                return []

            stmt = select(self.model_class).where(or_(*filters))

            if hasattr(self.model_class, "is_active"):
                stmt = stmt.where(self.model_class.is_active == True)  # noqa: E712

            result = await session.execute(stmt)
            return list(result.scalars().all())

