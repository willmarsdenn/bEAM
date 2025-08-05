"""Tests for delete methods"""

import pytest
import time

from bEAM import InforEAM

client = InforEAM("wmarsden", "password")

def test_delete_asset():
    """Test deleting an asset."""
    timestamp = int(time.time())
    asset_code = f"TEST-DELETE-{timestamp}"
    
    asset_data = {
        "code": asset_code,
        "description": "Test Asset for Deletion",
        "typeCode": "A",
        "typeDesc": "Asset",
        "statusCode": "I",
        "statusDesc": "Installed",
        "classCode": "CCSS02",
        "classDesc": "Consoles",
        "departmentCode": "CCIA",
        "model": "Test Model",
        "serialNumber": "SN-DELETE-123",
        "organization": "*",
    }
    
    created_code = client.create_equipment(asset_data)
    assert created_code == asset_code
    
    asset = client.get_equipment(asset_code)
    assert asset["code"] == asset_code
    
    client.delete_equipment(asset_code)
    
    with pytest.raises(Exception):
        client.get_equipment(asset_code)

