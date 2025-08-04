from bEAM import InforEAM

# Get equipment information using the context manager
with InforEAM("username", "password") as client:
    equipment = client.get_equipment("equipment_code")
    print(equipment["description"])

# Filter equipment to show only relevant fields
filtered = client.filter_equipment_info(equipment)

# Print filtered equipment data
print(filtered)

# Close the client
client.close()