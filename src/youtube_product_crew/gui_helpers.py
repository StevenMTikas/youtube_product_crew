"""
Helper functions for GUI CRUD operations.

Note on Return Values:
    Functions in this module return strings or lists of strings for display in
    the Gradio interface. Success messages are formatted with format_success(),
    error messages with format_error(). This pattern is intentional for GUI
    integration and allows errors to be displayed to users without raising
    exceptions. Errors are logged before being returned as formatted strings.
"""

# Standard library imports
from typing import Any, Callable, Dict, List, Optional

# Third-party imports
from sqlalchemy.exc import SQLAlchemyError

# Local application imports
from .logging_config import get_logger
from .utils import format_error, format_success, normalize_keywords

logger = get_logger(__name__)


def generic_add_interface(
    db_manager: Any, add_method: str, field_mapping: Dict[str, str], required_fields: List[str], **kwargs: Any
) -> str:
    """
    Generic add interface for database records via GUI.
    
    Validates required fields, normalizes data (especially keywords), and
    calls the database manager's add method. Returns formatted success or
    error messages suitable for display in the GUI.

    Args:
        db_manager: Database manager instance with an add method.
        add_method: Name of the add method on db_manager to call (e.g., "add_url").
        field_mapping: Dictionary mapping GUI field names to database field names.
            Keys are GUI field names, values are database field names.
        required_fields: List of required field names (using GUI field names).
            These fields must be present and non-empty.
        **kwargs: Field values from GUI, keyed by GUI field names.
            
    Returns:
        Formatted success message with record ID if successful, or formatted
        error message if validation fails or an error occurs.
        
    Raises:
        AttributeError: When add_method doesn't exist on db_manager.
        Exception: Any exception raised by the database manager's add method
            is caught and returned as an error message string.
    """
    try:
        # Validate required fields
        for field in required_fields:
            value = kwargs.get(field)
            if not value or (isinstance(value, str) and not value.strip()):
                field_display = field.replace("_", " ").title()
                return format_error(f"{field_display} is required")

        # Prepare data for database
        db_data = {}
        for gui_field, db_field in field_mapping.items():
            value = kwargs.get(gui_field)
            if value:
                # Special handling for keywords
                if "keyword" in gui_field.lower():
                    value = normalize_keywords(value)
                else:
                    value = value.strip()
            db_data[db_field] = value

        # Call the add method
        add_func = getattr(db_manager, add_method)
        record = add_func(**db_data)

        # Get display name (first non-None field value)
        display_name = next((v for v in db_data.values() if v), "Record")

        return format_success(f"Successfully added: {display_name} (ID: {record.id})")

    except AttributeError as e:
        logger.error(f"Method '{add_method}' not found on database manager: {e}")
        return format_error(f"Error adding record: Method not found - {str(e)}")
    except ValueError as e:
        logger.error(f"Invalid data provided for adding record: {e}")
        return format_error(f"Error adding record: Invalid data - {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error adding record: {e}")
        return format_error(f"Error adding record: {str(e)}")


def generic_get_interface(
    db_manager: Any, get_method: str, display_fields: List[str], **filters: Any
) -> List[List[str]]:
    """
    Generic get/list interface for database records via GUI.
    
    Retrieves records from the database and formats them as a list of rows
    for display in a Gradio Dataframe. Each row is a list of string values
    corresponding to the display_fields.

    Args:
        db_manager: Database manager instance with a get method.
        get_method: Name of the get method on db_manager to call (e.g., "get_urls").
        display_fields: List of field names to include in each row, in order.
            These should be valid attributes of the database model.
        **filters: Optional filter parameters to pass to the get method.
            Common filters include content_type, active_only, etc.
            
    Returns:
        List of rows, where each row is a list of string values. Boolean values
        are converted to "Active"/"Inactive", None values become empty strings.
        If an error occurs, returns a single row with an error message.
        
    Raises:
        AttributeError: When get_method doesn't exist on db_manager.
        Exception: Any exception raised by the database manager's get method
            is caught and returned as an error row.
    """
    try:
        get_func = getattr(db_manager, get_method)
        records = get_func(**filters)

        result = []
        for record in records:
            try:
                row = []
                for field in display_fields:
                    try:
                        value = getattr(record, field, "")
                        if value is None:
                            value = ""
                        elif isinstance(value, bool):
                            value = "Active" if value else "Inactive"
                        row.append(str(value))
                    except AttributeError as e:
                        # Field doesn't exist on record
                        logger.warning(f"Field '{field}' not found on record, using empty string: {e}")
                        row.append("")
                    except Exception as e:
                        # Unexpected error accessing field
                        logger.warning(f"Error accessing field '{field}' on record: {e}")
                        row.append("")
                result.append(row)
            except Exception as e:
                # Error processing a single record
                logger.warning(f"Error processing record: {e}")
                # Skip this record and continue with others
                continue

        return result

    except AttributeError as e:
        logger.error(f"Method '{get_method}' not found on database manager: {e}")
        return [[format_error(f"Method not found: {str(e)}")] + [""] * (len(display_fields) - 1)]
    except SQLAlchemyError as e:
        logger.error(f"Database error getting records: {e}")
        return [[format_error(f"Database error: {str(e)}")] + [""] * (len(display_fields) - 1)]
    except TypeError as e:
        # Invalid filter parameters
        logger.error(f"Invalid filter parameters for '{get_method}': {e}")
        return [[format_error(f"Invalid parameters: {str(e)}")] + [""] * (len(display_fields) - 1)]
    except Exception as e:
        logger.error(f"Unexpected error getting records: {e}")
        return [[format_error(f"Unexpected error: {str(e)}")] + [""] * (len(display_fields) - 1)]


def generic_search_interface(
    db_manager: Any,
    search_method: str,
    display_fields: List[str],
    search_term: str,
    fallback_get_method: Optional[str] = None,
) -> List[List[str]]:
    """
    Generic search interface for database records via GUI.
    
    Searches records in the database using the provided search term and formats
    results for display. If the search term is empty and a fallback method is
    provided, calls the fallback method instead.

    Args:
        db_manager: Database manager instance with search and get methods.
        search_method: Name of the search method on db_manager to call
            (e.g., "search_urls").
        display_fields: List of field names to include in each row, in order.
            These should be valid attributes of the database model.
        search_term: Search term to match against record fields. The search is
            typically case-insensitive and matches against multiple fields.
        fallback_get_method: Optional method name to call if search_term is empty.
            If provided and search_term is empty/whitespace, calls this method
            instead of search_method.
            
    Returns:
        List of rows matching the search term, where each row is a list of string
        values. Boolean values are converted to "Active"/"Inactive", None values
        become empty strings. If an error occurs, returns a single row with an
        error message.
        
    Raises:
        AttributeError: When search_method or fallback_get_method doesn't exist
            on db_manager.
        Exception: Any exception raised by the database manager's methods is
            caught and returned as an error row.
    """
    try:
        if (search_term is None or not search_term.strip()) and fallback_get_method:
            return generic_get_interface(db_manager, fallback_get_method, display_fields)

        search_func = getattr(db_manager, search_method)
        records = search_func(search_term.strip())

        result = []
        for record in records:
            row = []
            for field in display_fields:
                value = getattr(record, field, "")
                if value is None:
                    value = ""
                elif isinstance(value, bool):
                    value = "Active" if value else "Inactive"
                row.append(str(value))
            result.append(row)

        return result

    except AttributeError as e:
        method_name = search_method if search_term.strip() else fallback_get_method or search_method
        logger.error(f"Method '{method_name}' not found on database manager: {e}")
        return [[format_error(f"Method not found: {str(e)}")] + [""] * (len(display_fields) - 1)]
    except Exception as e:
        logger.error(f"Unexpected error searching records: {e}")
        return [[format_error(str(e))] + [""] * (len(display_fields) - 1)]


def generic_update_interface(
    db_manager: Any, update_method: str, id_value: str, field_mapping: Dict[str, str], **kwargs: Any
) -> str:
    """
    Generic update interface for database records via GUI.
    
    Validates the record ID, normalizes field values (especially keywords),
    and calls the database manager's update method. Returns formatted success
    or error messages suitable for display in the GUI.

    Args:
        db_manager: Database manager instance with an update method.
        update_method: Name of the update method on db_manager to call
            (e.g., "update_url").
        id_value: String representation of the record ID to update.
            Must be a valid integer when converted.
        field_mapping: Dictionary mapping GUI field names to database field names.
            Keys are GUI field names, values are database field names.
        **kwargs: Field values from GUI, keyed by GUI field names.
            Only non-empty values are included in the update.
            
    Returns:
        Formatted success message with record ID and display name if successful,
        or formatted error message if validation fails, record not found, or
        an error occurs.
        
    Raises:
        ValueError: When id_value cannot be converted to an integer.
            This is caught and returned as an error message string.
        AttributeError: When update_method doesn't exist on db_manager.
        Exception: Any exception raised by the database manager's update method
            is caught and returned as an error message string.
    """
    try:
        if id_value is None or not id_value.strip():
            return format_error("ID is required for updates")

        record_id = int(id_value.strip())

        # Prepare update data
        update_data = {}
        for gui_field, db_field in field_mapping.items():
            value = kwargs.get(gui_field)
            if value:
                # Special handling for keywords
                if "keyword" in gui_field.lower():
                    value = normalize_keywords(value)
                else:
                    value = value.strip()
                update_data[db_field] = value

        # Call the update method
        update_func = getattr(db_manager, update_method)
        updated_record = update_func(record_id, **update_data)

        if updated_record:
            # Get display name
            display_name = next(
                (
                    getattr(updated_record, f, None)
                    for f in field_mapping.values()
                    if getattr(updated_record, f, None)
                ),
                "Record",
            )
            return format_success(f"Successfully updated ID {record_id}: {display_name}")
        else:
            return format_error(f"Record with ID {record_id} not found")

    except ValueError as e:
        logger.error(f"Invalid ID format for update: {id_value} - {e}")
        return format_error("ID must be a valid number")
    except AttributeError as e:
        logger.error(f"Method '{update_method}' not found on database manager: {e}")
        return format_error(f"Error updating record: Method not found - {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error updating record: {e}")
        return format_error(f"Error updating record: {str(e)}")


def generic_delete_interface(db_manager: Any, delete_method: str, id_value: str) -> str:
    """
    Generic delete interface for database records via GUI.
    
    Validates the record ID and calls the database manager's delete method.
    Returns formatted success or error messages suitable for display in the GUI.

    Args:
        db_manager: Database manager instance with a delete method.
        delete_method: Name of the delete method on db_manager to call
            (e.g., "delete_url").
        id_value: String representation of the record ID to delete.
            Must be a valid integer when converted.
            
    Returns:
        Formatted success message with record ID if deletion was successful,
        or formatted error message if validation fails, record not found, or
        an error occurs.
        
    Raises:
        ValueError: When id_value cannot be converted to an integer.
            This is caught and returned as an error message string.
        AttributeError: When delete_method doesn't exist on db_manager.
        Exception: Any exception raised by the database manager's delete method
            is caught and returned as an error message string.
    """
    try:
        if id_value is None or not id_value.strip():
            return format_error("ID is required for deletion")

        record_id = int(id_value.strip())

        delete_func = getattr(db_manager, delete_method)
        success = delete_func(record_id)

        if success:
            return format_success(f"Successfully deleted ID {record_id}")
        else:
            return format_error(f"Record with ID {record_id} not found")

    except ValueError as e:
        logger.error(f"Invalid ID format for deletion: {id_value} - {e}")
        return format_error("ID must be a valid number")
    except AttributeError as e:
        logger.error(f"Method '{delete_method}' not found on database manager: {e}")
        return format_error(f"Error deleting record: Method not found - {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error deleting record: {e}")
        return format_error(f"Error deleting record: {str(e)}")
