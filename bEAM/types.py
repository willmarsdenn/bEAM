"""Type definitions for the bEAM package."""

from __future__ import annotations

from typing import TypedDict


class CustomField(TypedDict, total=False):
    """Custom field in equipment data."""
    code: str
    value: str
    label: str


class EquipmentData(TypedDict, total=False):
    """Equipment data from InforEAM."""
    code: str
    description: str
    classDesc: str
    statusDesc: str
    manufacturerCode: str
    serialNumber: str
    model: str
    hierarchyPositionCode: str
    hierarchyPositionDesc: str
    customField: list[CustomField]




