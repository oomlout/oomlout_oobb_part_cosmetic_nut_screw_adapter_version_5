"""Compatibility imports for scripts using the original root module."""

from components.print_profiles.p1s_print_kit import (
    CORE,
    add_printable_copy,
    validate_editable_copies,
    validate_kit_archive,
)

__all__ = ["CORE", "add_printable_copy", "validate_editable_copies", "validate_kit_archive"]
