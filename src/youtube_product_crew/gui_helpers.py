"""
Helper functions for GUI CRUD operations.
"""
from typing import List, Callable, Dict, Any
from .utils import normalize_keywords, format_error, format_success


def generic_add_interface(
    db_manager,
    add_method: str,
    field_mapping: Dict[str, str],
    required_fields: List[str],
    **kwargs
) -> str:
    """
    Generic add interface for database records.
    
    Args:
        db_manager: Database manager instance
        add_method: Name of the add method on db_manager
        field_mapping: Mapping of GUI field names to database field names
        required_fields: List of required field names (GUI names)
        **kwargs: Field values from GUI
    """
    try:
        # Validate required fields
        for field in required_fields:
            if not kwargs.get(field):
                field_display = field.replace('_', ' ').title()
                return format_error(f"{field_display} is required")
        
        # Prepare data for database
        db_data = {}
        for gui_field, db_field in field_mapping.items():
            value = kwargs.get(gui_field)
            if value:
                # Special handling for keywords
                if 'keyword' in gui_field.lower():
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
        
    except Exception as e:
        return format_error(f"Error adding record: {str(e)}")


def generic_get_interface(
    db_manager,
    get_method: str,
    display_fields: List[str],
    **filters
) -> List[List[str]]:
    """
    Generic get/list interface for database records.
    
    Args:
        db_manager: Database manager instance
        get_method: Name of the get method on db_manager
        display_fields: List of field names to display
        **filters: Filter parameters
    """
    try:
        get_func = getattr(db_manager, get_method)
        records = get_func(**filters)
        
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
        
    except Exception as e:
        return [[format_error(str(e))] + [""] * (len(display_fields) - 1)]


def generic_search_interface(
    db_manager,
    search_method: str,
    display_fields: List[str],
    search_term: str,
    fallback_get_method: str = None
) -> List[List[str]]:
    """
    Generic search interface for database records.
    
    Args:
        db_manager: Database manager instance
        search_method: Name of the search method on db_manager
        display_fields: List of field names to display
        search_term: Search term
        fallback_get_method: Method to call if search term is empty
    """
    try:
        if not search_term.strip() and fallback_get_method:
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
        
    except Exception as e:
        return [[format_error(str(e))] + [""] * (len(display_fields) - 1)]


def generic_update_interface(
    db_manager,
    update_method: str,
    id_value: str,
    field_mapping: Dict[str, str],
    **kwargs
) -> str:
    """
    Generic update interface for database records.
    
    Args:
        db_manager: Database manager instance
        update_method: Name of the update method on db_manager
        id_value: ID of record to update
        field_mapping: Mapping of GUI field names to database field names
        **kwargs: Field values from GUI
    """
    try:
        if not id_value.strip():
            return format_error("ID is required for updates")
        
        record_id = int(id_value.strip())
        
        # Prepare update data
        update_data = {}
        for gui_field, db_field in field_mapping.items():
            value = kwargs.get(gui_field)
            if value:
                # Special handling for keywords
                if 'keyword' in gui_field.lower():
                    value = normalize_keywords(value)
                else:
                    value = value.strip()
                update_data[db_field] = value
        
        # Call the update method
        update_func = getattr(db_manager, update_method)
        updated_record = update_func(record_id, **update_data)
        
        if updated_record:
            # Get display name
            display_name = next((getattr(updated_record, f, None) for f in field_mapping.values() if getattr(updated_record, f, None)), "Record")
            return format_success(f"Successfully updated ID {record_id}: {display_name}")
        else:
            return format_error(f"Record with ID {record_id} not found")
            
    except ValueError:
        return format_error("ID must be a valid number")
    except Exception as e:
        return format_error(f"Error updating record: {str(e)}")


def generic_delete_interface(
    db_manager,
    delete_method: str,
    id_value: str
) -> str:
    """
    Generic delete interface for database records.
    
    Args:
        db_manager: Database manager instance
        delete_method: Name of the delete method on db_manager
        id_value: ID of record to delete
    """
    try:
        if not id_value.strip():
            return format_error("ID is required for deletion")
        
        record_id = int(id_value.strip())
        
        delete_func = getattr(db_manager, delete_method)
        success = delete_func(record_id)
        
        if success:
            return format_success(f"Successfully deleted ID {record_id}")
        else:
            return format_error(f"Record with ID {record_id} not found")
            
    except ValueError:
        return format_error("ID must be a valid number")
    except Exception as e:
        return format_error(f"Error deleting record: {str(e)}")

