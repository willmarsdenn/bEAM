"""Simple InforEAM client for equipment operations."""

from __future__ import annotations

import json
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


    def bulk_get_equipment(self: Self, equipment_codes: list[str]) -> list[EquipmentData]:
        """Get equipment information for multiple equipment codes using the bulk API."""
        if not equipment_codes:
            raise ValueError("equipment_codes must be a list of equipment codes.")
            
        logger.info("Bulk getting equipment for %d codes using bulk API", len(equipment_codes))
        
        codes_param = ",".join(equipment_codes)
        
        try:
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

    def bulk_update_equipment(self: Self, equipment_codes: list[str], update: dict) -> None:
        """Bulk update equipment: applies the same update body to all equipment codes."""
        try:
            if not isinstance(equipment_codes, list) or not isinstance(update, dict):
                raise ValueError("equipment_codes must be a list and update must be a dictionary.")

            for code in equipment_codes:
                self.client.put(f"{code}", json=update)
                logger.info("Bulk updating equipment: %s with data: %s", code, update)

            logger.info("Bulk update completed for %d equipment codes.", len(equipment_codes))
        except ValueError as e:
            logger.error("Invalid input for bulk_update_equipment: %s", e)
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

    
    def bulk_create_equipment(self: Self, new_assets: list[dict]) -> list[str]:
        """Bulk create equipment from a list of dictionaries.
        
        Returns a list of equipment codes for the created assets.
        """
        try:
            if not isinstance(new_assets, list):
                raise ValueError("new_assets must be a list of dictionaries.")
            
            created_codes = []
            for asset in new_assets:
                code = self.create_equipment(asset)
                created_codes.append(code)
            
            logger.info("Bulk create completed for %d assets.", len(new_assets))
            return created_codes
        except ValueError as e:
            logger.error("Invalid input for bulk_create_equipment: %s", e)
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
