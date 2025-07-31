"""Simple InforEAM client for equipment operations."""

from __future__ import annotations

from typing import TYPE_CHECKING, Self

import httpx

if TYPE_CHECKING:
    from .types import *  # noqa: F403


class InforEAM:
    def __init__(self: Self, username: str | None = None, password: str | None = None) -> None:
        """Initialise the InforEAM client.

        Optionally, authenticate the client by providing a username and password.
        """
        self.base_url = "https://cmmsx.cern.ch/WSHub/REST/apis/"
        self.authenticated = False
        
        headers = {}
        if username and password:
            headers.update({
                "INFOR_USER": username,
                "INFOR_PASSWORD": password,
            })
            self.authenticated = True
        elif username or password:
            msg = "Either provide username and password, or neither"
            raise ValueError(msg)

        self.client = httpx.Client(
            base_url=self.base_url,
            headers=headers,
            timeout=30.0,
        )


    def get_equipment(self: Self, equipment_code: str) -> EquipmentData:
        """Get equipment information by code."""
        response = self.client.get(f"equipment/{equipment_code}")
        response.raise_for_status()
        return response.json()["data"]



    def filter_equipment_info(self: Self, info: EquipmentData) -> dict[str, str]:
        """Filter equipment info to only interesting data."""
        desired_fields = ["code", "description", "classDesc", "statusDesc",
                          "manufacturerCode", "serialNumber", "model",
                          "hierarchyPositionCode", "hierarchyPositionDesc"]
        desired_custom_fields = [
            "VCF00037",  # MAC address
            "FC152",  # OS
            "FC126",  # Hostname
        ]
        
        filtered_info = {k: info.get(k, "") for k in desired_fields}

        custom_fields = info.get("customField", [])
        for field_code in desired_custom_fields:
            field = next((f for f in custom_fields if f.get("code") == field_code), None)
            if field:
                filtered_info[field.get("label", field_code)] = field.get("value", "")

        return filtered_info

    def close(self: Self) -> None:
        """Close the HTTP client."""
        self.client.close()

    def __enter__(self: Self) -> Self:
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit."""
        self.close()
