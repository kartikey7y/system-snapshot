"""Output formatting utilities."""
from enum import Enum
from typing import List, NamedTuple


class ChangeType(Enum):
    """Type of change detected."""
    UNCHANGED = "UNCHANGED"
    CHANGED = "CHANGED"
    ADDED = "ADDED"
    REMOVED = "REMOVED"


class DiffEntry(NamedTuple):
    """A single diff entry."""
    component: str
    change_type: ChangeType
    details: str


def format_diff_table(diffs: List[DiffEntry]) -> str:
    """Format diff entries as a table."""
    output_lines = []
    output_lines.append("Component          | Status     | Details")
    output_lines.append("───────────────────┼────────────┼─────────────────────────")
    
    for diff in diffs:
        status = diff.change_type.value
        
        # Truncate long component names and details
        component = diff.component[:18] if len(diff.component) > 18 else diff.component
        details = diff.details[:25] if len(diff.details) > 25 else diff.details
        
        output_lines.append(f"{component:<19} | {status:<11} | {details}")
    
    return "\n".join(output_lines)
