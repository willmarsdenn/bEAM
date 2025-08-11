# bEAM

A simple Python library for InforEAM equipment operations at CERN, hopefully used alongside LandyBee.

***Please ensure you set any test assets to out of service*** 

Any questions or feedback (william.edward.marsden@cern.ch) or (will.marsden@stfc.ac.uk)

## Installation

```bash
pip install -e .
```

## Usage

# Initialization

```python
from bEAM import InforEAM

# Initialize with authentication
with InforEAM("username", "password") as client:
    print(client.get_equipment("INVENTORY-ASSET-CODE"))
```

# Get Equipment

```python
# Get single equipment by code
equipment = client.get_equipment("HCCWOHP809-H3000011")
print(equipment["description"])

# Get multiple equipment at once
equipment_list = client.bulk_get_equipment(["CODE1", "CODE2", "CODE3"])

# Get equipment with auto-increment (from CODE1 to CODE10)
equipment_range = client.bulk_get_equipment(["CODE1"], auto_increment=True, last_code="CODE10")
```

# Create Equipment

```python
# Create a new asset with required fields
new_asset = {
    "code": "TEST-ASSET-001",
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
        "code": "VCF00037",  # MAC Address field
        "value": "00:11:22:33:44:55",
    }],
}

# Create the equipment asset
created_code = client.create_equipment(new_asset)
print(f"Created asset: {created_code}")

# Create multiple assets at once
assets_to_create = [new_asset, another_asset]
created_codes = client.bulk_create_equipment(assets_to_create)

# Create multiple assets with auto-increment codes
base_asset = {"code": "TEST-001", "description": "Base asset", ...}
created_codes = client.bulk_create_equipment([base_asset], auto_increment=True)

# Clone an existing asset with new details
cloned_asset = client.clone_equipment(
    equipment_code="ORIGINAL-CODE",
    new_code="CLONED-CODE", 
    new_hostname="new-hostname",
    new_macAddress="AA:BB:CC:DD:EE:FF",
    new_serialNumber="NEW-SERIAL-123"
)
```

# Update Equipment

```python
# Update basic equipment information
client.update_equipment_code("OLD-CODE", "NEW-CODE")
client.update_equipment_description("ASSET-CODE", "Updated description")
client.update_equipment_alias("ASSET-CODE", "new-alias")
client.update_equipment_status("ASSET-CODE", "Installed")

# Update technical details
client.update_equipment_hostname("ASSET-CODE", "new-hostname")
client.update_equipment_mac_address("ASSET-CODE", "AA:BB:CC:DD:EE:FF")
client.update_equipment_os("ASSET-CODE", "Red Hat Enterprise Linux 9")

# Update location and service status
client.update_equipment_position("ASSET-CODE", "ROOM-001")
client.update_equipment_outOfService("ASSET-CODE", True)  # Set out of service
client.update_equipment_outOfService("ASSET-CODE", False)  # Set in service

# Update custom fields
custom_fields = [
    {"code": "FC152", "value": "Red Hat Enterprise Linux"},  # OS field
    {"code": "FC126", "value": "server-hostname"}            # Hostname field
]
client.update_equipment_custom("ASSET-CODE", custom_fields)

# Bulk update multiple assets
updates = [
    {
        "code": "CODE1", 
        "outOfService": True, 
        "customField": [{"code": "FC152", "value": "Ubuntu 22.04"}]
    },
    {
        "code": "CODE2", 
        "description": "Updated description",
        "customField": [{"code": "FC152", "value": "Windows 11"}]
    }
]
client.bulk_update_equipment(updates)

# Bulk update with auto-increment (from CODE1 to CODE10)
base_update = {
    "outOfService": True, 
    "customField": [{"code": "FC152", "value": "Red Hat Enterprise Linux"}]
}
client.bulk_update_equipment(
    [{"code": "CODE1", **base_update}], 
    auto_increment=True, 
    last_code="CODE10"
)
```

# Search Equipment

```python
# Search by hostname (checks both position and alias fields)
equipment = client.search_equipment_by_hostname("server-hostname")

# Search by model name
results = client.search_equipment_by_model("HP ELITEDESK 800 G9", limit=5)

# Search by serial number
results = client.search_equipment_by_serial("SN12345", limit=3, ContainsOrEqual=True)

# Get the latest asset by model
latest_asset = client.get_latest_asset_by_model("Dell OptiPlex")

# Get the next available asset code for a model
next_code = client.get_next_asset_code_by_model("HP ELITEDESK 800 G9")
```

# Helper Methods

```python
# Generate incremented asset codes
next_code = client.generate_incremented_code("ITEM-001")  # Returns "ITEM-002"
next_code = client.generate_incremented_code("SERVER-99")  # Returns "SERVER-100"
```

# Data Filtering

```python
# Filter equipment to show only relevant fields
equipment = client.get_equipment("ASSET-CODE")
filtered = client.filter_equipment_info(equipment)

# Filter bulk equipment data
equipment_list = client.bulk_get_equipment(["CODE1", "CODE2", "CODE3"])
bulk_filtered = client.filter_bulk_equipment_info(equipment_list)

# Filter with custom fields selection
custom_filtered = client.filter_equipment_custom(
    equipment_list, 
    custom_fields=["code", "model", "serialNumber", "description", "VCF00037"]
)
```

# Data Export

```python
# Get equipment data to export
equipment_data = client.bulk_get_equipment(["CODE1", "CODE2", "CODE3"])

# Export to CSV with optional empty row filtering
client.export_to_csv(equipment_data, "equipment.csv", skip_empty_rows=True)

# Export to JSON
client.export_to_json(equipment_data, "equipment.json")

# Generate SQL INSERT statements
sql_statements = client.export_to_sql(equipment_data, "equipment_table")
print(sql_statements)
```

# Data Import

```python
# Import equipment data from CSV file
equipment_data = client.import_from_csv("equipment_data.csv")

# Import equipment data from JSON file
equipment_data = client.import_from_json("equipment_data.json")

# Use imported data for updates or creation
for equipment in equipment_data:
    client.update_equipment_description(equipment["code"], equipment["description"])
```

### Methods Reference

## GET METHODS

- `get_equipment(equipment_code: str) -> EquipmentData` - Get equipment information by code
- `bulk_get_equipment(equipment_codes: list[str], auto_increment: bool = False, last_code: str = "") -> list[EquipmentData]` - Get equipment information for multiple equipment codes using the bulk API. Set `auto_increment=True` to automatically increment from the first code to `last_code`

## POST (CREATE) METHODS

- `create_equipment(new_asset: dict) -> str` - Create a new equipment/asset, returns the equipment code
- `bulk_create_equipment(new_assets: list[dict], auto_increment: bool = False) -> list[str]` - Bulk create equipment from a list of dictionaries, returns list of equipment codes. Set `auto_increment=True` to automatically increment codes from the first asset
- `clone_equipment(equipment_code: str, new_code: str, new_hostname: str, new_macAddress: str, new_serialNumber: str) -> EquipmentData` - Clone an existing equipment/asset with new MAC address, hostname, and serial number

## PUT (UPDATE) METHODS

- `update_equipment_code(equipment_code: str, new_code: str)` - Update the equipment code
- `update_equipment_description(equipment_code: str, description: str)` - Update the description of the equipment
- `update_equipment_os(equipment_code: str, os: str)` - Update the OS of the equipment (custom field FC152)
- `update_equipment_hostname(equipment_code: str, hostname: str)` - Update the hostname of the equipment (custom field FC126)
- `update_equipment_mac_address(equipment_code: str, mac_address: str)` - Update the MAC address of the equipment (custom field VCF00037)
- `update_equipment_alias(equipment_code: str, alias: str)` - Update the alias of the equipment
- `update_equipment_status(equipment_code: str, status: str)` - Update the statusDesc of the equipment
- `update_equipment_outOfService(equipment_code: str, out_of_service: bool)` - Update the outOfService status (boolean) of the equipment
- `update_equipment_position(equipment_code: str, position_code: str)` - Update the hierarchyPositionCode of the equipment
- `update_equipment_custom(equipment_code: str, custom_fields: list[dict])` - Update custom fields of the equipment
- `bulk_update_equipment(updates: list[dict], auto_increment: bool = False, last_code: str = "") -> list[EquipmentData]` - Update multiple assets with a list of update dictionaries. Set `auto_increment=True` to automatically increment from the first code to `last_code`

## SEARCH METHODS

- `search_equipment_by_model(model: str, limit: int = 1, sort_desc: bool = True) -> list[EquipmentData]` - Search for equipment by model name
- `search_equipment_by_hostname(hostname: str) -> EquipmentData` - Search for equipment by hostname (searches both position and alias fields)
- `search_equipment_by_serial(serial: str, limit: int = 1, ContainsOrEqual: bool = True, sort_desc: bool = True) -> list[EquipmentData]` - Search for equipment by serial number (CONTAINS or EQUALS)
- `get_latest_asset_by_model(model: str) -> EquipmentData` - Get the most recently created asset with the specified model
- `get_next_asset_code_by_model(model: str) -> str` - Get the next available asset code for a given model

## HELPER METHODS

- `generate_incremented_code(base_code: str) -> str` - Generate a new incremented asset code based on the base code

## DATA FILTERING METHODS

- `filter_equipment_info(info: EquipmentData) -> dict[str, str]` - Filter equipment data to relevant fields
- `filter_bulk_equipment_info(bulk_info: list[EquipmentData]) -> list[dict[str, str]]` - Filter bulk equipment data from the bulk_get_equipment method
- `filter_equipment_custom(equipment: EquipmentData | list[EquipmentData], custom_fields: list[str]) -> EquipmentData | list[EquipmentData]` - Filter equipment data to only specified custom fields

## DATA EXPORT METHODS

- `export_to_csv(equipment_data: list[EquipmentData] | EquipmentData, filename: str, skip_empty_rows: bool = True)` - Export equipment data to CSV with optional empty row filtering
- `export_to_json(equipment_data: list[EquipmentData] | EquipmentData, filename: str)` - Export equipment data to JSON format
- `export_to_sql(equipment_data: list[EquipmentData] | EquipmentData, table_name: str) -> str` - Generate SQL INSERT statements for equipment data

## DATA IMPORT METHODS

- `import_from_csv(filename: str) -> list[EquipmentData]` - Import CSV data for updating or creating equipment assets
- `import_from_json(filename: str) -> list[EquipmentData]` - Import JSON data for updating or creating equipment assets