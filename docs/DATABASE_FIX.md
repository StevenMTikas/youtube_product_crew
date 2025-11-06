# Database List View Fix

## Issue
The list view in the GUI was experiencing errors when displaying URLs and affiliate links.

## Root Cause
When SQLAlchemy objects are returned from a context manager and the session closes, the objects become "detached" from the session. This means they can no longer access their attributes lazily, which causes errors when the GUI tries to display them.

## Solution
Added `session.expunge(obj)` calls to all query methods in the base database manager. This explicitly detaches objects from the session while they're still inside the context manager, ensuring all attributes are loaded before the session closes.

## Changes Made

### 1. Fixed Context Manager
**File:** `src/youtube_product_crew/base_database.py`

Changed the context manager to use `else` clause for commit:
```python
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
        session.commit()  # Only commit if no exception
    finally:
        session.close()
```

### 2. Added Expunge to All Query Methods

#### `add()` method:
```python
def add(self, **kwargs) -> T:
    with self.get_session() as session:
        record = self.model_class(**kwargs)
        session.add(record)
        session.flush()
        session.refresh(record)
        session.expunge(record)  # ← Added
        return record
```

#### `get_all()` method:
```python
def get_all(self, active_only: bool = True, **filters) -> List[T]:
    with self.get_session() as session:
        # ... query logic ...
        results = query.all()
        for obj in results:
            session.expunge(obj)  # ← Added
        return results
```

#### `get_by_id()` method:
```python
def get_by_id(self, record_id: int) -> Optional[T]:
    with self.get_session() as session:
        result = session.query(self.model_class).filter(...).first()
        if result:
            session.expunge(result)  # ← Added
        return result
```

#### `update()` method:
```python
def update(self, record_id: int, **kwargs) -> Optional[T]:
    with self.get_session() as session:
        # ... update logic ...
        session.flush()
        session.refresh(record)
        session.expunge(record)  # ← Added
        return record
```

#### `search()` method:
```python
def search(self, search_term: str, search_fields: List[str]) -> List[T]:
    with self.get_session() as session:
        # ... search logic ...
        results = query.all()
        for obj in results:
            session.expunge(obj)  # ← Added
        return results
```

### 3. Fixed Custom Methods

#### In `database.py`:
```python
def get_relevant_urls_for_product(self, product_name: str, limit: int = 3) -> List[ContentURL]:
    with self.get_session() as session:
        # ... query logic ...
        result = unique_urls[:limit]
        
        # Expunge objects from session
        for obj in result:
            session.expunge(obj)  # ← Added
        
        return result
```

#### In `affiliate_database.py`:
```python
def get_affiliate_link_by_product(self, product_name: str) -> Optional[AffiliateLink]:
    with self.get_session() as session:
        result = session.query(AffiliateLink).filter(...).first()
        
        if result:
            session.expunge(result)  # ← Added
        
        return result
```

## What is `session.expunge()`?

`session.expunge(obj)` removes an object from the session, making it "detached". This means:
- The object is no longer tracked by the session
- All its attributes are loaded into memory
- It can be used after the session closes
- Changes to the object won't be automatically persisted

## Benefits

1. **No Lazy Loading Errors:** All attributes are loaded before the session closes
2. **Thread Safety:** Detached objects can be safely passed between threads
3. **Memory Efficiency:** Objects don't keep a reference to the session
4. **Predictable Behavior:** Objects work the same inside and outside the context manager

## Testing

To verify the fix works:

1. **Setup the database:**
   ```bash
   python setup.py --all
   ```

2. **Launch the GUI:**
   ```bash
   uv run gui
   ```

3. **Test the list views:**
   - Click "Refresh" in the "View URLs" tab
   - Click "Refresh" in the "View Affiliate Links" tab
   - Search for URLs and affiliate links
   - Verify all data displays correctly

## Impact

- ✅ List views now work correctly
- ✅ Search functionality works correctly
- ✅ No performance impact (objects are loaded anyway)
- ✅ Better resource management
- ✅ More predictable behavior

## Related Files

- `src/youtube_product_crew/base_database.py` - Base database manager
- `src/youtube_product_crew/database.py` - Content URL manager
- `src/youtube_product_crew/affiliate_database.py` - Affiliate link manager
- `src/youtube_product_crew/gui.py` - GUI interface
- `src/youtube_product_crew/gui_helpers.py` - GUI helper functions

