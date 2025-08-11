"""Simple InforEAM client for equipment operations."""

from __future__ import annotations

import json
import csv
import re
from typing import TYPE_CHECKING, Self

import httpx
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from .types import *  # noqa: F403


class InforEAM:
    def __init__(self: Self, username: str | None = None, password: str | None = None) -> None:
        """Initialise the InforEAM client.

        Optionally, authenticate the client by providing a username and password.
        """
        self.base_url = "https://cmmsx.cern.ch/WSHub/REST/apis/equipment/"
        self.authenticated = False
        
        headers = {}
        if username and password:
            headers.update({
                "INFOR_USER": username,
                "INFOR_PASSWORD": password,
            })
            self.authenticated = True
        elif username or password:
            logger.error("Username and password must both be provided or neither for authentication to work, some methods require authentication.")
            raise ValueError("Both username and password must be provided for authentication.")

        self.client = httpx.Client(
            base_url=self.base_url,
            headers=headers,
            timeout=30.0,
        )




    ## GET METHODS



    def get_equipment(self: Self, equipment_code: str) -> EquipmentData:
        """Get equipment information by code."""
        try:
            response = self.client.get(f"{equipment_code}")
            logger.debug("Equipment data retrieved: %s", response.json())
            response.raise_for_status()
            return response.json()["data"]
        except Exception as e:
            logger.error("Failed to get equipment %s: %s", equipment_code, e)
            raise

    def bulk_get_equipment(self: Self, equipment_codes: list[str], auto_increment: bool = False, last_code: str = "") -> list[EquipmentData]:
        """Get equipment information for multiple equipment codes using the bulk API.

        Set auto-increment to true to automatically increment to the next code, until the last code is reached.

        response = client.bulk_get_equipment(["TEST-ASSET-001"], auto_increment=True, last_code="TEST-ASSET-010")
        """
        if not equipment_codes:
            raise ValueError("equipment_codes must be a list of equipment codes.")
            
        logger.info("Bulk getting equipment for %d codes using bulk API", len(equipment_codes))
        
        codes_param = ",".join(equipment_codes)
        
        try:

            if auto_increment:
                if not last_code:
                    raise ValueError("last_code must be provided when auto_increment is True.")
                
                incremented_codes = []
                current_code = self.generate_incremented_code(equipment_codes[0])
                while current_code != last_code:
                    incremented_codes.append(current_code)
                    current_code = self.generate_incremented_code(current_code)

                codes_param = ",".join(incremented_codes)
                codes_param = equipment_codes[0] + "," + codes_param + "," + last_code
                logger.info("Using incremented codes for bulk API: %s", codes_param)
                logger.debug("Last code for increment: %s", last_code)

            response = self.client.get(f"list/{codes_param}")
            logger.debug("Bulk equipment data retrieved: %s", response.json())
            response.raise_for_status()
            
            response_data = response.json()
            
            results = []
            if "data" in response_data and "responseList" in response_data["data"]:
                for item in response_data["data"]["responseList"]:
                    if item.get("status") == "OK" and "response" in item:
                        results.append(item["response"])
                    else:
                        error_msg = item.get("errorMessage", "Unknown error")
                        logger.warning("Failed to retrieve equipment: %s", error_msg)
            else:
                logger.error("Unexpected response structure: %s", response_data)
                raise ValueError("Unexpected API response structure")
                
            logger.info("Successfully retrieved %d equipment records", len(results))
            return results
            
        except Exception as e:
            logger.error("Failed to bulk get equipment: %s", e)
            raise




    ## SEARCH METHODS


    def search_equipment_by_model(self: Self, model: str, limit: int = 1, sort_desc: bool = True) -> list[EquipmentData]:
        """Search for equipment by model name."""
        if not self.authenticated:
            raise ValueError("Authentication required for search operations.")
            
        grid_url = "https://cmmsx.cern.ch/WSHub/REST/apis/grids/OSOBJA/data"
        
        grid_request = {
            "rowCount": limit,
            "gridFilter": [{
                "fieldName": "model",
                "operator": "EQUALS",
                "fieldValue": model,
            }],
            "gridSort": [{
                "sortBy": "equipmentno",
                "sortType": "DESC" if sort_desc else "ASC",
            }],
        }
        
        try:
            response = self.client.post(grid_url, json=grid_request)
            response.raise_for_status()
            response_data = response.json()
            
            logger.debug("Search by model response: %s", response_data)
            
            if "data" not in response_data:
                logger.warning("No equipment found with model: %s", model)
                return []
                
            results = response_data["data"]
            if not results:
                logger.warning("No equipment found with model: %s", model)
                return []
                
            equipment_list = []
            for item in results:
                equipment_code = item.get("equipmentno", "")
                if equipment_code:
                    equipment_data = self.get_equipment(equipment_code)
                    equipment_list.append(equipment_data)
            
            logger.info("Found %d equipment with model: %s", len(equipment_list), model)
            return equipment_list
            
        except httpx.HTTPStatusError as e:
            logger.error("Failed to search equipment by model: %s", e)
            if e.response is not None:
                logger.error("Response content: %s", e.response.text)
            raise
        except Exception as e:
            logger.error("Error searching equipment by model: %s", e)
            raise

    def search_equipment_by_serial(self: Self, serial: str, limit: int = 1, ContainsOrEqual: bool = True, sort_desc: bool = True) -> list[EquipmentData]:
        """Search for equipment by serial number."""
        if not self.authenticated:
            raise ValueError("Authentication required for search operations.")
            
        grid_url = "https://cmmsx.cern.ch/WSHub/REST/apis/grids/OSOBJA/data"

        grid_request = {
            "rowCount": limit,
            "gridFilter": [{
                "fieldName": "serialNumber",
                "operator": "CONTAINS" if ContainsOrEqual else "EQUALS",
                "fieldValue": serial,
            }],
            "gridSort": [{
                "sortBy": "equipmentno",
                "sortType": "DESC" if sort_desc else "ASC",
            }],
        }
        
        try:
            response = self.client.post(grid_url, json=grid_request)
            response.raise_for_status()
            response_data = response.json()

            logger.debug("Search by serial response: %s", response_data)

            if "data" not in response_data:
                logger.warning("No equipment found with serial: %s", serial)
                return []
                
            results = response_data["data"]
            if not results:
                logger.warning("No equipment found with serial: %s", serial)
                return []
                
            equipment_list = []
            for item in results:
                equipment_code = item.get("equipmentno", "")
                if equipment_code:
                    equipment_data = self.get_equipment(equipment_code)
                    equipment_list.append(equipment_data)

            logger.info("Found %d equipment with serial: %s", len(equipment_list), serial)
            return equipment_list
            
        except httpx.HTTPStatusError as e:
            logger.error("Failed to search equipment by serial: %s", e)
            if e.response is not None:
                logger.error("Response content: %s", e.response.text)
            raise
        except Exception as e:
            logger.error("Error searching equipment by serial: %s", e)
            raise


    def search_equipment_by_hostname(self: Self, hostname: str) -> EquipmentData:
        """Search for equipment by hostname."""
        if not self.authenticated:
            raise ValueError("Authentication required for search operations.")
            
        grid_url = "https://cmmsx.cern.ch/WSHub/REST/apis/grids/OSOBJA/data"
        
        grid_request = {
            "rowCount": 2,
            "params": {
                "fields": "alias",
            },
            "gridFilter": [{
                "fieldName": "position",  # For console
                "operator": "EQUALS",
                "fieldValue": hostname,
                "joiner": "OR",
            }, {
                "fieldName": "alias",  # For servers
                "operator": "EQUALS",
                "fieldValue": hostname,
                "joiner": "OR",
            }],
        }
        
        try:
            response = self.client.post(grid_url, json=grid_request)
            response.raise_for_status()
            response_data = response.json()
            
            logger.debug("Search by hostname response: %s", response_data)
            
            results = response_data.get("data", [])
            
            if len(results) > 1:
                raise ValueError(f"More than one asset found with hostname '{hostname}'.")
            
            if not results:
                raise ValueError(f"No asset with hostname '{hostname}' found.")
            
            equipment_code = results[0]["equipmentno"]
            return self.get_equipment(equipment_code)
            
        except httpx.HTTPStatusError as e:
            logger.error("Failed to search equipment by hostname: %s", e)
            if e.response is not None:
                logger.error("Response content: %s", e.response.text)
            raise
        except Exception as e:
            logger.error("Error searching equipment by hostname: %s", e)
            raise


    def get_latest_asset_by_model(self: Self, model: str) -> EquipmentData:
        """Get the most recently created asset with the specified model."""
        results = self.search_equipment_by_model(model, limit=1, sort_desc=True)
        
        if not results:
            raise ValueError(f"No asset with model '{model}' exists yet. "
                           "An initial asset needs to be manually created first.")
        
        return results[0]


    def generate_incremented_code(self: Self, base_code: str) -> str:
        """Generate a new incremented asset code based on the base code."""
        ending_digits_pattern = r"^(.+?)(\d+)$"
        
        match = re.match(ending_digits_pattern, base_code)
        if not match:
            raise ValueError(f"The asset code '{base_code}' does not end in "
                           "a number, making it impossible to increment.")

        prefix = match.group(1)
        ending_digits = match.group(2)
        
        incremented_number = int(ending_digits) + 1
        new_ending = str(incremented_number).zfill(len(ending_digits))
        
        return prefix + new_ending


    def get_next_asset_code_by_model(self: Self, model: str) -> str:
        """Get the next available asset code for a given model."""
        latest_asset = self.get_latest_asset_by_model(model)
        latest_code = latest_asset["code"]
        return self.generate_incremented_code(latest_code)




    ## UPDATE METHODS
    



    def update_equipment_code(self: Self, equipment_code: str, new_code: str) -> None:
        """Update the equipment code."""
        try:
            data = {"code": new_code}
            response = self.client.put(f"{equipment_code}", json=data)
            logger.info("Updating equipment code: %s to %s", equipment_code, new_code)
            logger.debug("Request body:\n%s", data)
            response.raise_for_status()
        except Exception as e:
            logger.error("Failed to update equipment code: %s", e)
            raise


    def update_equipment_os(self: Self, equipment_code: str, os: str) -> None:
        """Update the OS of the equipment."""
        try:
            data = {"customField": [{"code": "FC152", "value": os}]}
            response = self.client.put(f"{equipment_code}", json=data)
            logger.info("Updating equipment OS: %s to %s", equipment_code, os)
            logger.debug("Request body:\n%s", data)
            response.raise_for_status()
        except Exception as e:
            logger.error("Failed to update equipment OS: %s", e)
            raise


    def update_equipment_hostname(self: Self, equipment_code: str, hostname: str) -> None:
        """Update the hostname of the equipment."""
        try:
            data = {"customField": [{"code": "FC126", "value": hostname}]}
            response = self.client.put(f"{equipment_code}", json=data)
            logger.info("Updating equipment hostname: %s to %s", equipment_code, hostname)
            logger.debug("Request body:\n%s", data)
            response.raise_for_status()
        except Exception as e:
            logger.error("Failed to update equipment hostname: %s", e)
            raise


    def update_equipment_description(self: Self, equipment_code: str, description: str) -> None:
        """Update the description of the equipment."""
        try:
            data = {"description": description}
            response = self.client.put(f"{equipment_code}", json=data)
            logger.info("Updating equipment description: %s to %s", equipment_code, description)
            logger.debug("Request body:\n%s", data)
            response.raise_for_status()
        except Exception as e:
            logger.error("Failed to update equipment description: %s", e)
            raise


    def update_equipment_mac_address(self: Self, equipment_code: str, mac_address: str) -> None:
        """Update the MAC address of the equipment."""
        try:
            data = {"customField": [{"code": "VCF00037", "value": mac_address}]}
            response = self.client.put(f"{equipment_code}", json=data)
            logger.info("Updating equipment MAC address: %s to %s", equipment_code, mac_address)
            logger.debug("Request body:\n%s", data)
            response.raise_for_status()
        except Exception as e:
            logger.error("Failed to update equipment MAC address: %s", e)
            raise


    def update_equipment_alias(self: Self, equipment_code: str, alias: str) -> None:
        """Update the alias of the equipment."""
        try:
            data = {"alias": alias}
            response = self.client.put(f"{equipment_code}", json=data)
            logger.info("Updating equipment alias: %s to %s", equipment_code, alias)
            logger.debug("Request body:\n%s", data)
            response.raise_for_status()
        except Exception as e:
            logger.error("Failed to update equipment alias: %s", e)
            raise


    def update_equipment_status(self: Self, equipment_code: str, status: str) -> None:
        """Update the statusDesc of the equipement."""
        try:
            data = {"statusDesc": status}
            response = self.client.put(f"{equipment_code}", json=data)
            logger.info("Updating equipment status: %s to %s", equipment_code, status)
            logger.debug("Request body:\n%s", data)
            response.raise_for_status()
        except Exception as e:
            logger.error("Failed to update equipment status: %s", e)
            raise


    def update_equipment_outOfService(self: Self, equipment_code: str, out_of_service: bool) -> None:
        """Update the outOfService status (boolean) of the equipment."""
        try:
            data = {"outOfService": out_of_service}
            response = self.client.put(f"{equipment_code}", json=data)
            logger.debug("Updating equipment outOfService status: %s to %s", equipment_code, out_of_service)
            logger.debug("Request body:\n%s", data)
            response.raise_for_status()
        except Exception as e:
            logger.error("Failed to update equipment outOfService status: %s", e)
            raise


    def update_equipment_position(self: Self, equipment_code: str, position_code: str) -> None:
        """Update the hierarchyPositionCode of the equipment."""
        try:
            data = {"hierarchyPositionCode": position_code}
            response = self.client.put(f"{equipment_code}", json=data)
            logger.info("Updating equipment position: %s to %s", equipment_code, position_code)
            logger.debug("Request body:\n%s", data)
            response.raise_for_status()
        except Exception as e:
            logger.error("Failed to update equipment position: %s", e)
            raise

    def update_equipment_custom(self: Self, equipment_code: str, custom_fields: list[dict]) -> None:
        """Update custom fields of the equipment."""
        try:
            if not isinstance(custom_fields, list):
                raise ValueError("custom_fields must be a list of dictionaries.")
            
            data = {"customField": custom_fields}
            response = self.client.put(f"{equipment_code}", json=data)
            logger.info("Updating equipment custom fields: %s", equipment_code)
            logger.debug("Request body:\n%s", data)
            response.raise_for_status()
        except Exception as e:
            logger.error("Failed to update equipment custom fields: %s", e)
            raise

    def bulk_update_equipment(self: Self, updates: list[dict], auto_increment: bool = False, last_code: str = "") -> list[EquipmentData]:
        """Update equipment information for multiple equipment codes using the bulk API.
        
        Set auto-increment to true to automatically increment to the next code, until the last code is reached.
        response = client.bulk_update_equipment([{"code": "TEST-ASSET-001", "description": "Updated Description"}], auto_increment=True, last_code="TEST-ASSET-010")
        """
        if not updates:
            raise ValueError("Either equipment_codes or update must be provided.")

        logger.info("Bulk updating equipment for %d codes using bulk API", len(updates))
        
        try:
            update_data = updates.copy() if updates else []

            if auto_increment:
                if not last_code:
                    raise ValueError("last_code must be provided when auto_increment is True.")

                incremented_codes = [updates[0]["code"]]
                current_code = updates[0]["code"]

                while current_code != last_code:
                    current_code = self.generate_incremented_code(current_code)
                    incremented_codes.append(current_code)

                logger.info("Using incremented codes for bulk API: %s", incremented_codes)
                logger.debug("Last code for increment: %s", last_code)

                if len(update_data) == 1:
                    base_update = update_data[0].copy()
                    update_data = []
                    for code in incremented_codes:
                        item_update = base_update.copy()
                        item_update["code"] = code
                        update_data.append(item_update)
                else:
                    for i, item in enumerate(update_data):
                        if i < len(incremented_codes):
                            item["code"] = incremented_codes[i]
            else:
                logger.info("Auto-increment is disabled, using provided codes as is.")
                for i, item in enumerate(update_data):
                    if i < len(updates) and "code" not in item:
                        item["code"] = updates[i]["code"]

            logger.debug("Bulk updating equipment with data: %s", update_data)

            response = self.client.put(f"list", json=update_data)
            response.raise_for_status()
            
            response_data = response.json()

            logger.info("Successfully updated %d equipment records", len(response_data.get("data", [])))
            return response_data.get("data", [])

        except Exception as e:
            logger.error("Failed to bulk update equipment: %s", e)
            raise




    ## CREATE METHODS




    def create_equipment(self: Self, new_asset: dict) -> str:
        """Create a new equipment/asset by converting the dictionary to JSON.
        
        Returns the equipment code of the created asset as a string.
        """
        logger.debug("Creating new equipment with data: %s", new_asset)
        if not isinstance(new_asset, dict):
            logger.error("new_asset must be a dictionary.")
            raise ValueError("new_asset must be a dictionary.")

        try:
            response = self.client.post("", json=new_asset)
            logger.debug("Request body:\n%s", new_asset)
            response.raise_for_status()
            response_data = response.json()
            logger.debug("Creating equipment with response: %s", response_data)
            return response_data.get("data", response_data)
        except httpx.HTTPStatusError as e:
            logger.error("Failed to create equipment: %s", e)
            if e.response is not None:
                logger.error("Response content: %s", e.response.text)
            raise

    def bulk_create_equipment(self: Self, new_assets: list[dict], auto_increment: bool = False) -> list[str]:
        """Bulk create equipment from a list of dictionaries, set auto-increment to true to automatically increment from the first code in the dictionary.

        Returns a list of equipment codes for the created assets.

        Required Fields:
        {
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
        """
        try:
            if not isinstance(new_assets, list):
                raise ValueError("new_assets must be a list of dictionaries.")
            
            if auto_increment:
                if not new_assets or not isinstance(new_assets[0], dict):
                    raise ValueError("new_assets must contain at least one dictionary with a 'code' field for auto-increment.")
                
                last_code = new_assets[0].get("code", "")
                for code in new_assets:
                    if not isinstance(code, dict) or "code" not in code:
                        raise ValueError("Each item in new_assets must be a dictionary with a 'code' field.")
                    code["code"] = self.generate_incremented_code(last_code)
                    last_code = code["code"]

                logger.info("Auto-incremented codes generated for %d assets.", len(new_assets))
                logger.debug("Bulk creating equipment with auto-incremented codes: %s", new_assets)
            else:
                logger.info("Auto-increment is disabled, using provided codes as is.")
                logger.debug("Bulk creating equipment with data: %s", new_assets)
            
            response_data = self.client.post("list", json=new_assets).json()
            all_codes = []

            if "data" in response_data and "responseList" in response_data["data"]:
                for item in response_data["data"]["responseList"]:
                    if item.get("status") == "OK" and "response" in item:
                        all_codes.append(item["response"])
                    else:
                        error_msg = item.get("errorMessage", "Unknown error")
                        logger.warning("Failed to retrieve equipment: %s", error_msg)
            else:
                logger.error("Unexpected response structure: %s", response_data)
                raise ValueError("Unexpected API response structure")
            

            logger.info("Bulk create completed for %d assets.", len(new_assets))
            return all_codes
        except ValueError as e:
            logger.error("Invalid input for bulk_create_equipment: %s", e)
            raise
        
    def clone_equipment(self: Self, equipment_code: str, new_code: str, new_hostname: str, new_macAddress: str, new_serialNumber: str) -> EquipmentData:
        """Clone an existing equipment/asset by code, with new MAC Address and Serial Number. Return the new equipment data."""
        try:
            existing_equipment = self.get_equipment(equipment_code)
            logger.debug("Cloning equipment: %s", existing_equipment)

            new_equipment = existing_equipment.copy()
            new_equipment["code"] = new_code
            new_equipment["description"] += " (Clone)"
            new_equipment["serialNumber"] = new_serialNumber
            new_equipment["customFieldMap"] = new_equipment.get("customFieldMap", {})
            new_equipment["customFieldMap"]["VCF00037"] = new_macAddress
            new_equipment["hierarchyPositionCode"] = new_hostname
            

            created_equipment = self.create_equipment(new_equipment)
            created_equipment = new_equipment
            logger.info("Equipment cloned successfully: %s", created_equipment["code"])
            logger.debug("Created equipment data: %s", created_equipment)

            return created_equipment
        except Exception as e:
            logger.error("Failed to clone equipment: %s", e)
            raise




    ## EXPORT METHODS




    def export_to_csv(self: Self, equipment_data: list[EquipmentData] | EquipmentData, filename: str, skip_empty_rows: bool = True) -> None:
        """Export equipment data to a CSV file."""
        import csv
        
        if isinstance(equipment_data, dict):
            equipment_data = [equipment_data]
        
        if not equipment_data:
            logger.warning("No equipment data to export.")
            return
        
        try:
            with open(filename, mode='w', newline='', encoding='utf-8') as csvfile:
                fieldnames = list(equipment_data[0].keys())
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                rows_written = 0
                
                for item in equipment_data:
                    if skip_empty_rows and not any(str(value).strip() for value in item.values()):
                        continue
                    
                    writer.writerow(item)
                    rows_written += 1
                    
            logger.info("Equipment data exported to %s successfully. %d rows written (filtered %d empty rows).", 
                       filename, rows_written, len(equipment_data) - rows_written)
        except Exception as e:
            logger.error("Failed to export equipment data to CSV: %s", e)
            raise

    def export_to_json(self: Self, equipment_data: list[EquipmentData] | EquipmentData, filename: str) -> None:
        """Export equipment data to a JSON file."""
        import json
        
        if isinstance(equipment_data, dict):
            equipment_data = [equipment_data]
        
        if not equipment_data:
            logger.warning("No equipment data to export.")
            return
        
        try:
            with open(filename, mode='w', encoding='utf-8') as jsonfile:
                json.dump(equipment_data, jsonfile, indent=4)
                
            logger.info("Equipment data exported to %s successfully.", filename)
        except Exception as e:
            logger.error("Failed to export equipment data to JSON: %s", e)
            raise

    def export_to_sql(self: Self, equipment_data: list[EquipmentData] | EquipmentData, table_name: str) -> str:
        """Export equipment data to an SQL insert statement."""
        if isinstance(equipment_data, dict):
            equipment_data = [equipment_data]
            
        if not equipment_data:
            logger.warning("No equipment data to export.")
            return ""
        
        sql_statements = []
        for item in equipment_data:
            columns = ', '.join(item.keys())
            values = ', '.join("'" + str(value).replace("'", "''") + "'" for value in item.values())
            sql_statements.append(f"INSERT INTO {table_name} ({columns}) VALUES ({values});")
        
        sql_script = '\n'.join(sql_statements)
        logger.info("SQL export completed for %d records.", len(equipment_data))
        return sql_script
    
    def filter_equipment_info(self: Self, info: EquipmentData) -> dict[str, str]:
        """Filter equipment info to only interesting data."""
        try:
            desired_fields = ["code", "description", "classDesc", "statusDesc",
                              "manufacturerCode", "serialNumber", "model",
                              "hierarchyPositionCode", "hierarchyPositionDesc",
                              "serialNumber", "departmentDesc", "stateDesc"]
            desired_custom_fields = [
                "VCF00037",  # MAC address
                "FC152",  # OS
                "FC126",  # Hostname
            ]

            logger.debug("Filtering equipment info: %s", info)
            
            filtered_info = {k: info.get(k, "") for k in desired_fields}

            custom_fields = info.get("customField", [])
            for field_code in desired_custom_fields:
                field = next((f for f in custom_fields if f.get("code") == field_code), None)
                if field:
                    filtered_info[field.get("label", field_code)] = field.get("value", "")

            return filtered_info
        except Exception as e:
            logger.error("Failed to filter equipment info: %s", e)
            raise


    def filter_bulk_equipment_info(self: Self, bulk_info: list[EquipmentData]) -> list[dict[str, str]]:
        """Filter bulk equipment info to only interesting data."""
        try:
            results = []
            for equipment in bulk_info:
                custom_field_map = equipment.get("customFieldMap", {})
                
                desired_fields = ["code", "description", "classDesc", "statusDesc",
                                  "manufacturerCode", "serialNumber", "model",
                                  "hierarchyPositionCode", "hierarchyPositionDesc",
                                  "departmentDesc", "stateDesc"]
                
                filtered_info = {k: equipment.get(k, "") for k in desired_fields}
                
                filtered_info["MAC Address"] = custom_field_map.get("VCF00037", "")
                filtered_info["OS"] = custom_field_map.get("FC152", "")
                filtered_info["Hostname"] = custom_field_map.get("FC126", "")
                
                results.append(filtered_info)
            
            return results
        except Exception as e:
            logger.error("Failed to filter bulk equipment info: %s", e)
            raise

    def filter_equipment_custom(self: Self, equipment: EquipmentData | list[EquipmentData], custom_fields: list[str]) -> EquipmentData | list[EquipmentData]:
        """Filter desired fields of the equipment data, including custom fields (e.g., 'VCF00037')."""
        try:
            if not isinstance(custom_fields, list):
                raise ValueError("custom_fields must be a list of desired fields to be filtered.")

            def extract_fields(item):
                filtered_info: EquipmentData = {}
                for field in custom_fields:
                    if field in item:
                        filtered_info[field] = item.get(field, "")
                if "customField" in item and isinstance(item["customField"], list):
                    for field in custom_fields:
                        custom = next((f for f in item["customField"] if f.get("code") == field), None)
                        if custom:
                            filtered_info[field] = custom.get("value", "")
                if "customFieldMap" in item and isinstance(item["customFieldMap"], dict):
                    for field in custom_fields:
                        if field in item["customFieldMap"]:
                            filtered_info[field] = item["customFieldMap"][field]
                return filtered_info

            if isinstance(equipment, list):
                return [extract_fields(item) for item in equipment]
            else:
                return extract_fields(equipment)
        except Exception as e:
            logger.error("Failed to filter equipment custom fields: %s", e)
            raise




    ## IMPORT METHODS



    def import_from_csv(self: Self, filename: str) -> list[EquipmentData]:
        """Import equipment data from a CSV file."""
        try:
            with open(filename, mode='r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                equipment_data = [row for row in reader if any(row.values())]
            return equipment_data
        except Exception as e:
            logger.error("Failed to import equipment data from CSV: %s", e)
            raise

    def import_from_json(self: Self, filename: str) -> list[EquipmentData]:
        """Import equipment data from a JSON file."""
        try:
            with open(filename, mode='r', encoding='utf-8') as jsonfile:
                equipment_data = json.load(jsonfile)
            return equipment_data
        except Exception as e:
            logger.error("Failed to import equipment data from JSON: %s", e)
            raise




    ## CONTEXT MANAGER METHODS




    def close(self: Self) -> None:
        """Close the HTTP client."""
        self.client.close()

    def __enter__(self: Self) -> Self:
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit."""
        self.close()
