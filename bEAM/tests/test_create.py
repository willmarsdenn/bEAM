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

def test_bulk_create_assets_with_autoincrement():
    """Test bulk creating assets."""
    timestamp = int(time.time())
    asset_codes = [f"TEST-ASSET-{timestamp}-{i}" for i in range(1, 2)]

    new_assets = [
        {
            "code": asset_code,
            "description": f"Bulk Test Asset {i}",
            "typeCode": "A",
            "typeDesc": "Asset",
            "statusCode": "I",
            "statusDesc": "Installed",
            "classCode": "CCSS02",
            "classDesc": "Consoles",
            "departmentCode": "CCIA",
            "model": "Test Model For Bulk Creation",
            "serialNumber": "SN-123456789",
            "organization": "*",
            "customField": [{
                "code": "VCF00037",
                "value": "00:11:22:33:44:55",
            }],
        } for i, asset_code in enumerate(asset_codes, start=1)
    ]

    created_codes = client.bulk_create_equipment(True, new_assets)

    assert len(created_codes) == len(asset_codes)
    assert all(code in asset_codes for code in created_codes)

def test_clone_equipment():
    """Test cloning an existing equipment."""
    original_code = "HCCWOHP809-H3000011"
    clone_code = client.clone_equipment(original_code, "CLONE-HCCWOHP809-H3000011", "CWE-774-TST90", "00:11:22:33:44:55", "SN/123456789")
    
    cloned_equipment = clone_code
    assert cloned_equipment["code"] == clone_code["code"]
    assert cloned_equipment["hierarchyPositionCode"] == "CWE-774-TST90"
    assert cloned_equipment["customField"][9]["value"] == "00:11:22:33:44:55"
    assert cloned_equipment["serialNumber"] == "SN/123456789"