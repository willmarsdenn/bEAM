"""Tests for get methods."""

import pytest
from bEAM import InforEAM

client = InforEAM("wmarsden", "password")

def test_get_equipment():
    """Test getting equipment."""
    equipment = client.get_equipment("HCCWOHP809-H3000011")
    assert equipment["code"] == "HCCWOHP809-H3000011"

def test_bulk_get_equipment():
    """Test getting bulk equipment."""
    equipment = client.bulk_get_equipment(["HCCWOHP809-H3000011", "HCCWOHP809-H3000008"])
    assert equipment[0]["code"] == "HCCWOHP809-H3000011"
    assert equipment[1]["code"] == "HCCWOHP809-H3000008"

def test_bulk_get_equipment_auto_increment():
    """Test bulk getting equipment with auto-increment."""
    equipment = client.bulk_get_equipment(["HCCWOHP809-H3000008"], auto_increment=True, last_code="HCCWOHP809-H3000011")
    assert len(equipment) > 0
    assert all("HCCWOHP809-H3000" in eq["code"] for eq in equipment)
