"""Tests for search methods."""

import pytest
from bEAM import InforEAM

client = InforEAM("wmarsden", "password")

def test_generate_incremented_code():
    """Test generating incremented asset codes."""
    
    assert client.generate_incremented_code("TEST-001") == "TEST-002"
    assert client.generate_incremented_code("ASSET-123") == "ASSET-124"
    
    assert client.generate_incremented_code("PREFIX-0001") == "PREFIX-0002"
    assert client.generate_incremented_code("ABC-0099") == "ABC-0100"
    
    assert client.generate_incremented_code("ITEM-1") == "ITEM-2"
    assert client.generate_incremented_code("DEVICE-99") == "DEVICE-100"


def test_generate_incremented_code_invalid():
    """Test error handling for invalid codes."""
    with pytest.raises(ValueError, match="does not end in a number"):
        client.generate_incremented_code("NO-NUMBERS-HERE")
    
    with pytest.raises(ValueError, match="does not end in a number"):
        client.generate_incremented_code("ENDS-WITH-LETTER-A")


def test_search_equipment_by_model():
    """Test searching equipment by model."""
    results = client.search_equipment_by_model("HP ELITEDESK 800 G9 DESKTOP MI", limit=5)
    assert isinstance(results, list)

def test_search_equipment_by_serial_number():
    """Test searching equipment by serial number."""
    results = client.search_equipment_by_serial("RJ00A6003823")
    assert isinstance(results, list)

def test_search_equipment_by_hostname():
    """Test searching equipment by hostname."""
    try:
        equipment = client.search_equipment_by_hostname("cwe-774-tst9")
        assert isinstance(equipment, dict)
        assert "code" in equipment
    except ValueError as e:
        assert "No asset with hostname" in str(e) or "More than one asset" in str(e)