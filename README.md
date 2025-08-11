# bEAM

A simple Python library for InforEAM equipment operations at CERN, hopefully used alongside LandyBee.

***Please ensure you set any test assets to out of service*** 

Any questions or feedback (william.edward.marsden@cern.ch) or (will.marsden@stfc.ac.uk)

## Installation

```bash
pip install -e .
```

## Usage

```python
from bEAM import InforEAM

# Initialize with authentication
with InforEAM("username", "password") as client:
    # Get single equipment
    equipment = client.get_equipment("HCCWOHP809-H3000011")
    print(equipment["description"])
    
    # Get multiple equipment at once
    equipment_list = client.bulk_get_equipment(["CODE1", "CODE2", "CODE3"])
    
    # Get equipment with auto-increment (from CODE1 to CODE10)
    equipment_range = client.bulk_get_equipment(["CODE1"], auto_increment=True, last_code="CODE10")
    
    # Filter equipment to show only relevant fields
    filtered = client.filter_equipment_info(equipment)
    
    # Create new equipment
    new_asset = {
        "code": "NEW-ASSET-001",
        "description": "New Test Asset",
        "typeCode": "A",
        "statusCode": "I",
        "classCode": "CCSS02",
        "departmentCode": "CCIA",
        "organization": "*"
    }
    created_code = client.create_equipment(new_asset)
    
    # Update equipment
    client.update_equipment_description("ASSET-CODE", "Updated description")
    client.update_equipment_hostname("ASSET-CODE", "new-hostname")

    # Search for equipment
    equipment = client.search_equipment_by_hostname("new-hostname")
    results = client.search_equipment_by_model("HP ELITEDESK 800 G9 DESKTOP MI", limit=5)

    ###### Returns "ITEM-2" ######
    client.generate_incremented_code("ITEM-1") == "ITEM-2"
    
    # Make asset out of service
    client.update_equipment_outOfService("ASSET-CODE", True)

    # Make multiple assets out of service and update their operating systems
    updates = [
        {"code": "CODE1", "outOfService": True, "customField": [{"code": "FC152", "value": "Red Hat Enterprise Linux"}]},
        {"code": "CODE2", "outOfService": True, "customField": [{"code": "FC152", "value": "Red Hat Enterprise Linux"}]},
        {"code": "CODE3", "outOfService": True, "customField": [{"code": "FC152", "value": "Red Hat Enterprise Linux"}]}
    ]
    client.bulk_update_equipment(updates)
    
    # Update multiple assets with auto-increment (from CODE1 to CODE10)
    base_update = {"outOfService": True, "customField": [{"code": "FC152", "value": "Red Hat Enterprise Linux"}]}
    client.bulk_update_equipment([{"code": "CODE1", **base_update}], auto_increment=True, last_code="CODE10")
```

### Methods

## GET 

- `get_equipment(equipment_code: str) -> EquipmentData` - Get equipment information by code
- `bulk_get_equipment(equipment_codes: list[str], auto_increment: bool = False, last_code: str = "") -> list[EquipmentData]` - Get equipment information for multiple equipment codes using the bulk API. Set `auto_increment=True` to automatically increment from the first code to `last_code`

## POST (CREATE)

- `create_equipment(new_asset: dict) -> str` - Create a new equipment/asset, returns the equipment code
- `bulk_create_equipment(new_assets: list[dict], auto_increment: bool = False) -> list[str]` - Bulk create equipment from a list of dictionaries, returns list of equipment codes. Set `auto_increment=True` to automatically increment codes from the first asset

## PUT (UPDATE)

- `update_equipment_code(equipment_code: str, new_code: str)` - Update the equipment code
- `update_equipment_description(equipment_code: str, description: str)` - Update the description of the equipment
- `update_equipment_os(equipment_code: str, os: str)` - Update the OS of the equipment
- `update_equipment_hostname(equipment_code: str, hostname: str)` - Update the hostname of the equipment
- `update_equipment_mac_address(equipment_code: str, mac_address: str)` - Update the MAC address of the equipment
- `update_equipment_alias(equipment_code: str, alias: str)` - Update the alias of the equipment
- `update_equipment_status(equipment_code: str, status: str)` - Update the statusDesc of the equipment
- `update_equipment_outOfService(equipment_code: str, out_of_service: bool)` - Update the outOfService status (boolean) of the equipment
- `update_equipment_position(equipment_code: str, position_code: str)` - Update the hierarchyPositionCode of the equipment
- `update_equipment_custom(equipment_code: str, custom_fields: list[dict])` - Update custom fields of the equipment
- `bulk_update_equipment(updates: list[dict], auto_increment: bool = False, last_code: str = "") -> list[EquipmentData]` - Update multiple assets with a list of update dictionaries. Set `auto_increment=True` to automatically increment from the first code to `last_code`

## SEARCH

- `search_equipment_by_model(model: str, limit: int = 1, sort_desc: bool = True) -> list[EquipmentData]` - Search for equipment by model name
- `search_equipment_by_hostname(hostname: str) -> EquipmentData` - Search for equipment by hostname (searches both position and alias fields)
- `search_equipment_by_serial(serial: str, limit: int = 1, ContainsOrEqual: bool = True, sort_desc: bool = True) -> list[EquipmentData]` - Search for equipment by serial number (CONTAINS or EQUALS)
- `get_latest_asset_by_model(model: str) -> EquipmentData` - Get the most recently created asset with the specified model
- `generate_incremented_code(base_code: str) -> str` - Generate a new incremented asset code based on the base code
- `get_next_asset_code_by_model(model: str) -> str` - Get the next available asset code for a given model

## DATA MANIPULATION

- `filter_equipment_info(info: EquipmentData) -> dict[str, str]` - Filter equipment data to relevant fields
- `filter_bulk_equipment_info(bulk_info: list[EquipmentData]) -> list[dict[str, str]]` - Filter bulk equipment data from the bulk_get_equipment method

