"""
Hybrid database manager that exposes synchronous and asynchronous APIs.

Provides a light wrapper combining the existing synchronous DB manager with
the new asynchronous counterpart so callers can gradually adopt async flows.
"""

# Standard library imports
from typing import Any


class HybridDBManager:
    """Hybrid database manager supporting both sync and async operations."""

    def __init__(self, sync_manager: Any, async_manager: Any) -> None:
        """
        Initialize the hybrid manager with sync and async implementations.

        Args:
            sync_manager: Instance of the synchronous BaseDBManager.
            async_manager: Instance of the asynchronous AsyncBaseDBManager.
        """
        self._sync = sync_manager
        self._async = async_manager

    # Synchronous API -----------------------------------------------------
    def add(self, **kwargs: Any) -> Any:
        """Delegate record creation to the synchronous manager."""
        return self._sync.add(**kwargs)

    def get_all(self, *args: Any, **kwargs: Any) -> Any:
        """Delegate listing to the synchronous manager."""
        return self._sync.get_all(*args, **kwargs)

    def get_by_id(self, record_id: int) -> Any:
        """Delegate primary key lookup to the synchronous manager."""
        return self._sync.get_by_id(record_id)

    def update(self, record_id: int, **kwargs: Any) -> Any:
        """Delegate updates to the synchronous manager."""
        return self._sync.update(record_id, **kwargs)

    def delete(self, record_id: int) -> bool:
        """Delegate deletes to the synchronous manager."""
        return self._sync.delete(record_id)

    def search(self, search_term: str, search_fields: list[str]) -> Any:
        """Delegate search operations to the synchronous manager."""
        return self._sync.search(search_term, search_fields)

    # Asynchronous API ----------------------------------------------------
    async def add_async(self, **kwargs: Any) -> Any:
        """Create a record via the asynchronous manager."""
        return await self._async.add(**kwargs)

    async def get_all_async(self, *args: Any, **kwargs: Any) -> Any:
        """List records via the asynchronous manager."""
        return await self._async.get_all(*args, **kwargs)

    async def get_by_id_async(self, record_id: int) -> Any:
        """Fetch a record by ID asynchronously."""
        return await self._async.get_by_id(record_id)

    async def update_async(self, record_id: int, **kwargs: Any) -> Any:
        """Update a record via the asynchronous manager."""
        return await self._async.update(record_id, **kwargs)

    async def delete_async(self, record_id: int) -> bool:
        """Delete a record via the asynchronous manager."""
        return await self._async.delete(record_id)

    async def search_async(self, search_term: str, search_fields: list[str]) -> Any:
        """Run asynchronous search queries."""
        return await self._async.search(search_term, search_fields)

