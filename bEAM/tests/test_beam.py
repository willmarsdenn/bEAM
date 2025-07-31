"""Tests for bEAM InforEAM client."""

import pytest
from unittest.mock import Mock, patch

from bEAM import InforEAM


def test_initialization():
    """Test client initialization."""
    # Without credentials
    client = InforEAM()
    assert not client.authenticated
    
    # With credentials
    client = InforEAM("user", "pass")
    assert client.authenticated
    
    # With only username should raise error
    with pytest.raises(ValueError):
        InforEAM("user")


@patch('httpx.Client')
def test_get_equipment(mock_client):
    """Test getting equipment."""
    mock_response = Mock()
    mock_response.json.return_value = {"data": {"code": "WS-001", "description": "Test"}}
    mock_response.raise_for_status.return_value = None
    
    mock_client_instance = Mock()
    mock_client_instance.get.return_value = mock_response
    mock_client.return_value = mock_client_instance
    
    client = InforEAM("user", "pass")
    result = client.get_equipment("WS-001")
    
    assert result["code"] == "WS-001"
    assert result["description"] == "Test"


def test_filter_equipment_info():
    """Test filtering equipment information."""
    client = InforEAM()
    
    equipment_data = {
        "code": "WS-001",
        "description": "Test Equipment",
        "classDesc": "Computer",
        "statusDesc": "Active",
        "manufacturerCode": "DELL",
        "serialNumber": "ABC123",
        "model": "OptiPlex",
        "hierarchyPositionCode": "POS-001",
        "hierarchyPositionDesc": "Test Position",
        "customField": [
            {"code": "VCF00037", "label": "MAC Address", "value": "AA:BB:CC:DD:EE:FF"},
            {"code": "FC152", "label": "OS", "value": "Linux"},
        ],
        "extraField": "Should be filtered out"
    }
    
    filtered = client.filter_equipment_info(equipment_data)
    
    assert filtered["code"] == "WS-001"
    assert filtered["description"] == "Test Equipment"
    assert filtered["MAC Address"] == "AA:BB:CC:DD:EE:FF"
    assert filtered["OS"] == "Linux"
    
    assert "extraField" not in filtered


def test_context_manager():
    """Test context manager functionality."""
    with patch('httpx.Client') as mock_client:
        mock_client_instance = Mock()
        mock_client.return_value = mock_client_instance
        
        with InforEAM("user", "pass") as client:
            assert client.authenticated
        
        mock_client_instance.close.assert_called_once()
