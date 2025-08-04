from bEAM import InforEAM

# Get equipment information using the context manager
with InforEAM("username", "password") as client:
    equipment = client.get_equipment("HCCWOHP809-H3000011")
    print(equipment["description"])

# Filter equipment to show only relevant fields
filtered = client.filter_equipment_info(equipment)
print(filtered)

# Close the client
client.close()