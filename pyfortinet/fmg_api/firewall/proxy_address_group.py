"""ProxyAddressGroup schema for FMG 7.6.7, FortiOS 7.4 ADOM objects.

Static declarations; no private schema file is needed at runtime.
"""

from typing import Literal

from pydantic import AliasChoices, BaseModel, Field, field_validator

from pyfortinet.fmg_api import FMGObject
from pyfortinet.fmg_api.firewall._values import as_list, reference_names, uuid_string


class ProxyAddressGroupTagging(BaseModel):
    """Fields for `pm.config.firewall.proxy-addrgrp.tagging`; omitted values are not written."""

    category: list[str] | None = Field(None, description=("Tag category."))
    name: str | None = Field(None, description=("Tagging entry name."))
    tags: list[str] | None = Field(None, description=("Tags."))

    @field_validator("tags", mode="before")
    @classmethod
    def normalize_as_list(cls, value: object) -> list[object] | None:
        return as_list(value)

    @field_validator("category", mode="before")
    @classmethod
    def normalize_reference_names(cls, value: object) -> list[str] | None:
        return reference_names(value)


class ProxyAddressGroup(FMGObject):
    """Fields for `pm.config.firewall.proxy-addrgrp`; omitted values are not written."""

    _url: str = "/pm/config/{scope}/obj/firewall/proxy-addrgrp/{proxy_addrgrp}"
    _master_keys = {"proxy_addrgrp": "name"}

    image_base64: str | None = Field(
        None, validation_alias=AliasChoices("_image-base64", "image_base64"), serialization_alias="_image-base64"
    )
    color: int | None = Field(
        None,
        description=(
            "Integer value to determine the color of the icon in the GUI (1 - 32, default = 0, which sets value to 1)."
        ),
    )
    comment: str | None = Field(None, description=("Optional comments."))
    member: list[str] | None = Field(None, description=("Members of address group."))
    name: str | None = Field(None, description=("Address group name."))
    tagging: list[ProxyAddressGroupTagging] | None = Field(None)
    type: Literal["src", "dst"] | None = Field(None, description=("Source or destination address group type."))
    uuid: str | None = Field(
        None, description=("Universally Unique Identifier (UUID; automatically assigned but can be manually reset).")
    )

    @field_validator("tagging", mode="before")
    @classmethod
    def normalize_as_list(cls, value: object) -> list[object] | None:
        return as_list(value)

    @field_validator("member", mode="before")
    @classmethod
    def normalize_reference_names(cls, value: object) -> list[str] | None:
        return reference_names(value)

    @field_validator("uuid")
    @classmethod
    def normalize_uuid(cls, value: str | None) -> str | None:
        return uuid_string(value)
