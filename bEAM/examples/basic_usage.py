from bEAM import InforEAM

with InforEAM("username", "password") as client:
    # Get single equipment
    equipment = client.get_equipment("HCCWOHP809-H3000011")
    print(equipment["description"])
    
    # Get multiple equipment at once
    equipment_list = client.bulk_get_equipment(["CODE1", "CODE2", "CODE3"])
    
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
    
    # Make asset out of service
    client.update_equipment_outOfService("ASSET-CODE", True)

    # Make multiple assets out of service and also update their operating systems.
    client.bulk_update_equipment(["CODE1", "CODE2", "CODE3"],
    {
        "outOfService": True,
        "customField": [{"code": "FC152", "value": "Red Hat Enterprise Linux"}]
    }
    )