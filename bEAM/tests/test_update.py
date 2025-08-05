"""Tests for update methods."""

import pytest

from bEAM import InforEAM

client = InforEAM("wmarsden", "password")

def test_update_equipment_position():
    """Test updating the position of the equipment."""
    client.update_equipment_position("HCCWOHP809-H3000011", "CWE-774-TST9")
    equipment = client.get_equipment("HCCWOHP809-H3000011")
    assert equipment["hierarchyPositionCode"] == "CWE-774-TST9"

def test_bulk_update_equipment():
    """Test bulk updating equipment."""
    response = client.bulk_update_equipment(
        ["TEST-ASSET-WILL-001", "TEST-ASSET-WILL-002"],
        {"outOfService": True}
    )
    assert response is None