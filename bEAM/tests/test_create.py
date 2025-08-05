"""Tests for create methods."""

import pytest
import time

from bEAM import InforEAM

client = InforEAM("wmarsden", "password")

def test_create_asset():
    """Test creating an asset."""
    timestamp = int(time.time())
    asset_code = f"TEST-ASSET-{timestamp}"
    
    asset_data = {
        "code": asset_code,
        "description": "Test Asset for Creation",
        "typeCode": "A",
        "typeDesc": "Asset",
        "statusCode": "I",
        "statusDesc": "Installed",
        "classCode": "CCSS02",
        "classDesc": "Consoles",
        "departmentCode": "CCIA",
        "model": "Test Model",
        "serialNumber": "SN-123456789",
        "organization": "*",
        "customField": [{
            "code": "VCF00037",
            "value": "00:11:22:33:44:55",
        }],

    }
    created_asset_code = client.create_equipment(asset_data)
    
    assert created_asset_code == asset_code
    assert isinstance(created_asset_code, str)