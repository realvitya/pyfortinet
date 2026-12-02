"""Firewall addresses, groups, and their embedded mapping data."""

import builtins
from ipaddress import IPv4Address, IPv4Interface
from typing import Union

from more_itertools import first
from pydantic import AliasChoices, BaseModel, Field, field_serializer, field_validator

from pyfortinet.fmg_api import FMGObject
from pyfortinet.fmg_api.common import Scope

from ._values import uuid_string
from .types import (
    ADDRESS_GROUP_CATEGORY,
    ADDRESS_GROUP_TYPE,
    ADDRESS_TYPE,
    CLEARPASS_SPT,
    DIRTY,
    ENABLE_DISABLE,
    OBJ_TYPE,
    SDN_ADDR_TYPE,
    SUB_TYPE,
)

# Address declares an API field named `list`; qualify builtin generics to avoid shadowing it.


class AddressTagging(BaseModel):
    category: str | None = None
    name: str | None = None
    tags: builtins.list[str] | None = None


class Address(FMGObject):
    """Address class for high-level operations

    Attributes:
        name (str): object name
        allow_routing (str): Defines whether the use of this address in the static route configuration
                             is enabled or disabled, with possible values being 'disable' or 'enable'.
        associated_interface (str|list[str]): object assigned to interface/zone name
        subnet (str|list[str]): subnet in x.x.x.x/x or [x.x.x.x, y.y.y.y] format
        cache_ttl (int): Defines the minimal TTL (Time To Live) of individual IP addresses in FQDN
                         cache measured in seconds.
        clearpass_spt (str): Represents the SPT (System Posture Token) value, indicating system status.
                             Possible values include 'healthy', 'quarantine', 'transition', etc.
        color (int): color code for the address object icon on the GUI.
        comment (str): comment for the address object.
        country (str): IP addresses associated to a specific country.
        dirty (str): Indicates whether the address is to be deleted; possible values 'dirty' or 'clean'.
        end_ip (str): The final IP address (inclusive) in the range for the address.
        epg_name (str): endpoint group name.
        fabric_object (str): Indicates the Security Fabric global object setting,
                             with possible values being 'disable' or 'enable'.
        filter (str): Match criteria filter.
        fqdn (str): Fully Qualified Domain Name address.
        fsso_group (builtins.list[str]): A list of FSSO group(s).
        interface (str): Name of interface whose IP address is to be used.
        list (builtins.list[AddressList]): List (TODO: figure out, docs don't help)
        macaddr (builtins.list[str]): Multiple MAC address ranges.
        node_ip_only (str): Defines whether only the collection of node addresses in Kubernetes
                            is enabled or disabled. Possible values are 'disable' or 'enable'.
        obj_id (str): Object ID for NSX.
        obj_tag (str): Tag of dynamic address object.
        obj_type (str): type of the object (IP, MAC)
        organization (str): Organization domain name (Syntax: organization/domain).
        policy_group (str): policy group name.
        sdn (str): SDN.
        sdn_addr_type (str): Type of addresses to collect.
        sdn_tag (str): SDN tag.
        start_ip (str): First IP address (inclusive) in the range for the address.
        sub_type (str): Indicates the sub-type of address.
                        Possible values include 'sdn', 'clearpass-spt', 'fsso', etc.
        subnet_name (str): Subnet name.
        tag_detection_level (str): Tag detection level of dynamic address object.
        tag_type (str): Tag type of dynamic address object.
        tagging (builtins.list[AddressTagging]): tagging details for this address.
        tenant (str): tenant related to this address.
        type (str): Indicates the type of address. Possible values include 'ipmask', 'iprange', 'fqdn', etc.
        uuid (str): Contains the Universally Unique Identifier (UUID; automatically assigned but can be manually reset).
        wildcard (str): This is the IP address and wildcard netmask.
        wildcard_fqdn (str): Contains a Fully Qualified Domain Name with wildcard characters.
        global_object (int): global object related to this address.
        mapping__scope (builtins.list[dict, Scope]): the mapping scope for this address.
    """

    class AddressList(BaseModel):
        ip: str | None = None
        net_id: str | None = Field(
            None, validation_alias=AliasChoices("net-id", "net_id"), serialization_alias="net-id"
        )
        obj_id: str | None = Field(
            None, validation_alias=AliasChoices("obj-id", "obj_id"), serialization_alias="obj-id"
        )

    _url: str = "/pm/config/{scope}/obj/firewall/address/{address}"
    _master_keys = {"address": "name"}
    name: str | None = Field(None, max_length=128)
    allow_routing: ENABLE_DISABLE | None = Field(
        None, validation_alias=AliasChoices("allow-routing", "allow_routing"), serialization_alias="allow-routing"
    )
    associated_interface: str | builtins.list[str] | None = Field(
        None,
        validation_alias=AliasChoices("associated-interface", "associated_interface"),
        serialization_alias="associated-interface",
    )
    cache_ttl: int | None = Field(
        None, validation_alias=AliasChoices("cache-ttl", "cache_ttl"), serialization_alias="cache-ttl"
    )
    clearpass_spt: CLEARPASS_SPT | None = Field(
        None, validation_alias=AliasChoices("clearpass-spt", "clearpass_spt"), serialization_alias="clearpass-spt"
    )
    color: int | None = None
    comment: str | None = None
    country: str | None = None
    dirty: DIRTY | None = None
    dynamic_mapping: Union[builtins.list["Address"], "Address"] | None = None
    end_ip: str | None = Field(None, validation_alias=AliasChoices("end-ip", "end_ip"), serialization_alias="end-ip")
    epg_name: str | None = Field(
        None, validation_alias=AliasChoices("epg-name", "epg_name"), serialization_alias="epg-name"
    )
    fabric_object: ENABLE_DISABLE | None = Field(
        None, validation_alias=AliasChoices("fabric-object", "fabric_object"), serialization_alias="fabric-object"
    )
    filter: str | None = None
    fqdn: str | None = None
    fsso_group: builtins.list[str] | None = Field(
        None, validation_alias=AliasChoices("fsso-group", "fsso_group"), serialization_alias="fsso-group"
    )
    interface: str | None = None
    list: builtins.list["AddressList"] | None = None
    macaddr: builtins.list[str] | None = None
    node_ip_only: ENABLE_DISABLE | None = Field(
        None, validation_alias=AliasChoices("node-ip-only", "node_ip_only"), serialization_alias="node-ip-only"
    )
    obj_id: str | None = Field(None, validation_alias=AliasChoices("obj-id", "obj_id"), serialization_alias="obj-id")
    obj_tag: str | None = Field(
        None, validation_alias=AliasChoices("obj-tag", "obj_tag"), serialization_alias="obj-tag"
    )
    obj_type: OBJ_TYPE | None = Field(
        None, validation_alias=AliasChoices("obj-type", "obj_type"), serialization_alias="obj-type"
    )
    organization: str | None = None
    policy_group: str | None = Field(
        None, validation_alias=AliasChoices("policy-group", "policy_group"), serialization_alias="policy-group"
    )
    sdn: str | None = None
    sdn_addr_type: SDN_ADDR_TYPE | None = Field(
        None, validation_alias=AliasChoices("sdn-addr-type", "sdn_addr_type"), serialization_alias="sdn-addr-type"
    )
    sdn_tag: str | None = Field(
        None, validation_alias=AliasChoices("sdn-tag", "sdn_tag"), serialization_alias="sdn-tag"
    )
    start_ip: str | None = Field(
        None, validation_alias=AliasChoices("start-ip", "start_ip"), serialization_alias="start-ip"
    )
    sub_type: SUB_TYPE | None = Field(
        None, validation_alias=AliasChoices("sub-type", "sub_type"), serialization_alias="sub-type"
    )
    subnet: str | builtins.list[str] | None = None
    subnet_name: str | None = Field(
        None, validation_alias=AliasChoices("subnet-name", "subnet_name"), serialization_alias="subnet-name"
    )
    tag_detection_level: str | None = Field(
        None,
        validation_alias=AliasChoices("tag-detection-level", "tag_detection_level"),
        serialization_alias="tag-detection-level",
    )
    tag_type: str | None = Field(
        None, validation_alias=AliasChoices("tag-type", "tag_type"), serialization_alias="tag-type"
    )
    tagging: builtins.list[AddressTagging] | None = None
    tenant: str | None = None
    type: ADDRESS_TYPE | None = None
    uuid: str | None = None
    wildcard: str | None = None
    wildcard_fqdn: str | None = Field(
        None, validation_alias=AliasChoices("wildcard-fqdn", "wildcard_fqdn"), serialization_alias="wildcard-fqdn"
    )
    # Mapping fields
    global_object: int | None = Field(
        None, validation_alias=AliasChoices("global-object", "global_object"), serialization_alias="global-object"
    )
    mapping__scope: dict | Scope | builtins.list[dict | Scope] | None = Field(
        None, validation_alias=AliasChoices("_scope", "mapping__scope"), serialization_alias="_scope"
    )

    @field_validator("subnet")
    def standardize_subnet(cls, v):
        """validator: x.x.x.x/y.y.y.y -> x.x.x.x/y

        API use this list form: ["1.2.3.4", "255.255.255.0"]
        Human use this form: "1.2.3.4/24"
        """
        if isinstance(v, list):
            return IPv4Interface("/".join(v)).compressed
        else:
            return IPv4Interface(v).compressed

    @field_validator("associated_interface")
    def standardize_assoc_iface(cls, v):
        """validator: FMG sends a list with a single element, replace with single element"""
        if isinstance(v, list):
            return first(v, None)
        else:
            return v

    @field_validator("allow_routing", mode="before")
    def validate_allow_routing(cls, v) -> ENABLE_DISABLE:
        return ENABLE_DISABLE.__dict__.get("__args__")[v] if isinstance(v, int) else v

    @field_validator("type", mode="before")
    def validate_type(cls, v) -> ADDRESS_TYPE:
        return ADDRESS_TYPE.__dict__.get("__args__")[v] if isinstance(v, int) else v

    @field_validator("clearpass_spt", mode="before")
    def validate_clearpass_spt(cls, v) -> CLEARPASS_SPT:
        return CLEARPASS_SPT.__dict__.get("__args__")[v] if isinstance(v, int) else v

    # @field_validator("dirty", mode="before")
    # def validate_dirty(cls, v: int) -> DIRTY:
    #     return DIRTY.__dict__.get("__args__")[v] if isinstance(v, int) else v
    # got value 2=dirty!

    @field_validator("end_ip", mode="before")
    def validate_end_ip(cls, v: str) -> str:
        assert IPv4Address(v)
        return v

    @field_validator("fabric_object", mode="before")
    def validate_fabric_object(cls, v) -> str:
        return ENABLE_DISABLE.__dict__.get("__args__")[v] if isinstance(v, int) else v

    @field_validator("node_ip_only", mode="before")
    def validate_node_ip_only(cls, v) -> str:
        return ENABLE_DISABLE.__dict__.get("__args__")[v] if isinstance(v, int) else v

    # @field_validator("obj_type", mode="before")
    # def validate_obj_type(cls, v: int) -> str:
    #     return OBJ_TYPE.__dict__.get("__args__")[v] if isinstance(v, int) else v
    # got value 7=ip!

    @field_validator("sdn_addr_type", mode="before")
    def validate_sdn_addr_type(cls, v) -> str:
        return SDN_ADDR_TYPE.__dict__.get("__args__")[v] if isinstance(v, int) else v

    @field_validator("start_ip", mode="before")
    def validate_start_ip(cls, v: str) -> str:
        assert IPv4Address(v)
        return v

    @field_validator("sub_type", mode="before")
    def validate_sub_type(cls, v) -> str:
        return SUB_TYPE.__dict__.get("__args__")[v] if isinstance(v, int) else v

    @field_validator("wildcard", mode="before")
    def validate_wildcard(cls, v) -> str:
        """Ensure wildcard address definition is correct (x.x.x.x y.y.y.y)"""
        if isinstance(v, list):
            return " ".join(IPv4Address(part).compressed for part in v)
        else:  # string
            return " ".join(IPv4Address(part).compressed for part in v.split())

    @field_validator("uuid", mode="before")
    def validate_uuid(cls, v) -> str:
        return uuid_string(v)


class AddressGroup(FMGObject):
    _url: str = "/pm/config/{scope}/obj/firewall/addrgrp/{addrgrp}"
    _master_keys: list = {"addrgrp": "name"}
    allow_routing: ENABLE_DISABLE | None = Field(
        None, validation_alias=AliasChoices("allow-routing", "allow_routing"), serialization_alias="allow-routing"
    )
    category: ADDRESS_GROUP_CATEGORY | None = "default"
    color: int | None = None
    comment: str | None = None
    dynamic_mapping: Union[builtins.list["AddressGroup"], "AddressGroup"] | None = None
    exclude: ENABLE_DISABLE | None = None
    exclude_member: builtins.list[Union[str, Address, "AddressGroup"]] | None = Field(
        None,
        max_length=5000,
        validation_alias=AliasChoices("exclude-member", "exclude_member"),
        serialization_alias="exclude-member",
    )
    fabric_object: ENABLE_DISABLE | None = Field(
        None,
        validation_alias=AliasChoices("fabric-object", "fabric_object"),
        serialization_alias="fabric-object",
    )
    member: builtins.list[Union[str, Address, "AddressGroup"]] | None = Field(None, max_length=5000)
    name: str | None = None
    tagging: builtins.list[AddressTagging] | None = None
    type: ADDRESS_GROUP_TYPE | None = "default"
    uuid: str | None = None
    # Mapping fields
    global_object: int | None = Field(
        None, validation_alias=AliasChoices("global-object", "global_object"), serialization_alias="global-object"
    )
    mapping__scope: dict | Scope | builtins.list[dict | Scope] | None = Field(
        None, validation_alias=AliasChoices("_scope", "mapping__scope"), serialization_alias="_scope"
    )

    @field_serializer("member", "exclude_member", when_used="unless-none")
    def member_names_only(self, members: builtins.list[Union[str, Address, "AddressGroup"]]) -> builtins.list[str]:
        """Ensure member names are passed to API as it is expected"""
        serialized = []
        for member in members:
            if isinstance(member, str):
                serialized.append(member)
                continue
            serialized.append(member.name)
        return serialized

    @field_validator("category", mode="before")
    def validate_category(cls, v) -> ADDRESS_GROUP_CATEGORY:
        return ADDRESS_GROUP_CATEGORY.__dict__.get("__args__")[v] if isinstance(v, int) else v

    @field_validator("allow_routing", "exclude", "fabric_object", mode="before")
    def validate_enable_disable(cls, v) -> ENABLE_DISABLE:
        return ENABLE_DISABLE.__dict__.get("__args__")[v] if isinstance(v, int) else v

    @field_validator("type", mode="before")
    def validate_type(cls, v) -> ADDRESS_GROUP_TYPE:
        return ADDRESS_GROUP_TYPE.__dict__.get("__args__")[v] if isinstance(v, int) else v

    @field_validator("uuid", mode="before")
    def validate_uuid(cls, v) -> str:
        return uuid_string(v)
