# bEAM

A simple Python library for InforEAM equipment operations at CERN, hopefully used alongside LandyBee.

## Installation

```bash
pip install -e .
```

## Usage

```python
from bEAM import InforEAM

# Initialise with your EAM credentials
client = InforEAM("your_username", "your_password")

# Get equipment information
equipment = client.get_equipment("HCCWOHP809-H3000011")
print(equipment["description"])

# Filter equipment to show only relevant fields
filtered = client.filter_equipment_info(equipment)

# Close the client
client.close()
```

### Context Manager (Recommended)

```python
with InforEAM("username", "password") as client:
    equipment = client.get_equipment("HCCWOHP809-H3000011")
    print(equipment["description"])
```

## API

### InforEAM(username=None, password=None)

Creates a new InforEAM client.

### Methods

- `get_equipment(equipment_code: str)` - Get equipment by code
- `filter_equipment_info(info: dict)` - Filter equipment data to relevant fields
- `close()` - Close the HTTP client

## Examples

See `examples/basic_usage.py` for a complete example.

## Development

```bash
# Install dev dependencies
pip install -e .[dev]

# Run tests
make test

# Format code
make format
```
