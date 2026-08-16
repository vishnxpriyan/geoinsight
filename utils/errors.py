"""
Error handling and user feedback utilities for GeoInsight AI
"""

import streamlit as st
from utils.logging import get_logger

logger = get_logger(__name__)


class GeoInsightError(Exception):
    """Base exception for GeoInsight AI"""
    pass


class LocationError(GeoInsightError):
    """Location validation/retrieval error"""
    pass


class DataError(GeoInsightError):
    """Data loading/validation error"""
    pass


class AnalysisError(GeoInsightError):
    """Analysis computation error"""
    pass


class NetworkError(GeoInsightError):
    """Network/connectivity error"""
    pass


def handle_error(error, context="Operation"):
    """
    Handle an error with logging and user feedback.
    
    Args:
        error: Exception object
        context: Brief description of what was being attempted
    """
    error_msg = str(error)
    logger.error(f"{context} failed: {error_msg}")
    
    # Provide user-friendly error messages
    if isinstance(error, LocationError):
        st.error(f"📍 Location Error: {error_msg}")
    elif isinstance(error, DataError):
        st.error(f"📊 Data Error: {error_msg}")
    elif isinstance(error, NetworkError):
        st.error(f"🌐 Network Error: {error_msg}\n\nCheck your internet connection or try again.")
    elif isinstance(error, AnalysisError):
        st.error(f"⚙️ Analysis Error: {error_msg}")
    else:
        st.error(f"❌ {context} failed: {error_msg}")


def show_info(message, title="ℹ️ Info"):
    """Show informational message to user."""
    logger.info(message)
    st.info(f"**{title}**\n\n{message}")


def show_warning(message, title="⚠️ Warning"):
    """Show warning message to user."""
    logger.warning(message)
    st.warning(f"**{title}**\n\n{message}")


def show_success(message):
    """Show success message to user."""
    logger.info(message)
    st.success(f"✅ {message}")


def validate_required_field(value, field_name):
    """
    Validate that a required field is provided.
    
    Args:
        value: Value to check
        field_name: Name of field for error message
        
    Raises:
        DataError: If value is None or empty
    """
    if value is None or (hasattr(value, '__len__') and len(value) == 0):
        raise DataError(f"{field_name} is required")


def ensure_list(value):
    """Convert value to list if it isn't already."""
    if isinstance(value, list):
        return value
    return [value] if value is not None else []
