from bEAM import InforEAM

# Initialise with your EAM credentials
client = InforEAM("your_username", "your_password")

# Get equipment information using the context manager
with InforEAM("username", "password") as client:
    equipment = client.get_equipment("HCCWOHP809-H3000011")
    print(equipment["description"])

# Filter equipment to show only relevant fields
filtered = client.filter_equipment_info(equipment)

# Close the client
client.close()