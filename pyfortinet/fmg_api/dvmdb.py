"""Device DB objects"""

from typing import Literal

from pydantic import AliasChoices, Field, IPvAnyAddress, field_validator

from pyfortinet.fmg_api import FMGObject
from pyfortinet.fmg_api.common import Scope

ADOM_FLAGS = Literal[
    "migration",
    "db_export",
    "no_vpn_console",
    "backup",
    "other_devices",
    "is_autosync",
    "per_device_wtp",
    "policy_check_on_install",
    "install_on_policy_check_fail",
    "auto_push_cfg",
    "per_device_fsw",
]
ADOM_MODE = Literal["ems", "gms", "provider"]
ADOM_RESTRICTED_PRDS = Literal[
    "fos",
    "foc",
    "fml",
    "fch",
    "fwb",
    "log",
    "fct",
    "faz",
    "fsa",
    "fsw",
    "fmg",
    "fdd",
    "fac",
    "fpx",
    "fna",
    "ffw",
    "fsr",
    "fad",
    "fdc",
    "fap",
    "fxt",
    "fts",
    "fai",
    "fwc",
    "fis",
    "fed",
    "fpa",
    "fabric",
]
CONF_STATUS = Literal["unknown", "insync", "outofsync"]
CONN_MODE = Literal["active", "passive"]
CONN_STATUS = Literal["UNKNOWN", "up", "down"]
DB_STATUS = Literal["unknown", "nomod", "mod"]
DEV_STATUS = Literal[
    "none",
    "unknown",
    "checkedin",
    "inprogress",
    "installed",
    "aborted",
    "sched",
    "retry",
    "canceled",
    "pending",
    "retrieved",
    "changed_conf",
    "sync_fail",
    "timeout",
    "rev_revert",
    "auto_updated",
]
OP_MODE = Literal["nat", "transparent"]
VDOM_TYPE = Literal["traffic", "admin"]
MGMT_MODE = Literal["unreg", "fmg", "faz", "fmgfaz"]
OS_TYPE = Literal[
    "unknown",
    "fos",
    "fsw",
    "foc",
    "fml",
    "faz",
    "fwb",
    "fch",
    "fct",
    "log",
    "fmg",
    "fsa",
    "fdd",
    "fac",
    "fpx",
    "fna",
    "ffw",
    "fsr",
    "fad",
    "fdc",
    "fap",
    "fxt",
    "fts",
    "fai",
    "fwc",
    "fis",
    "fed",
]
OS_VER = Literal["unknown", "0.0", "1.0", "2.0", "3.0", "4.0", "5.0", "6.0", "7.0", "8.0", "9.0"]
DEVICE_ACTION = Literal["add_model", "promote_unreg"]


class VDOM(FMGObject):
    """Device Virtual Domain"""

    # internal attributes
    _url = "/dvmdb/{scope}/device/{device}/vdom/{vdom}"
    _master_keys = {"vdom": "name"}
    # URL attributes
    device: str = Field("", exclude=True, description="Assigned device")
    # API attributes
    name: str | None = None
    comments: str | None = None
    meta_fields: dict[str, str] | None = Field(
        None, validation_alias=AliasChoices("meta fields", "meta_fields"), serialization_alias="meta fields"
    )
    opmode: OP_MODE | None = None
    status: str | None = None
    vdom_type: VDOM_TYPE | None = None
    # extra attributes
    assignment_info: list[dict[str, str]] | None = Field(
        None,
        validation_alias=AliasChoices("assignment info", "assignment_info"),
        serialization_alias="assignment info",
        exclude=True,
    )

    @field_validator("opmode", mode="before")
    def validate_opmode(cls, v) -> OP_MODE:
        return OP_MODE.__dict__.get("__args__")[v - 1] if isinstance(v, int) else v

    @field_validator("vdom_type", mode="before")
    def validate_vdom_type(cls, v) -> VDOM_TYPE:
        return VDOM_TYPE.__dict__.get("__args__")[v - 1] if isinstance(v, int) else v


ROLE = Literal["slave", "master"]


class HASlave(FMGObject):
    """HA Slave object to inspect HA members

    Attributes:
        conf_status (CONF_STATUS): member HA config sync status (with other members)
        #did (str): device ID (cluster name)
        #flags: undocumented
        idx (int): device number in cluster (0,1)
        name (str): member device name
        #oid (int): undocumented
        prio (int): HA priority
        role (ROLE): member role
        sn (str): serial number
        status (CONN_STATUS): status of HA member
    """

    conf_status: CONF_STATUS
    idx: int
    name: str
    prio: int
    role: ROLE
    sn: str
    status: CONN_STATUS

    @field_validator("conf_status", mode="before")
    def validate_conf_status(cls, v) -> CONF_STATUS:
        return CONF_STATUS.__dict__.get("__args__")[v] if isinstance(v, int) else v

    @field_validator("role", mode="before")
    def validate_role(cls, v) -> ROLE:
        return ROLE.__dict__.get("__args__")[v] if isinstance(v, int) else v

    @field_validator("status", mode="before")
    def validate_status(cls, v) -> CONN_STATUS:
        return CONN_STATUS.__dict__.get("__args__")[v] if isinstance(v, int) else v


class Device(FMGObject):
    """ADOM level Device object

    Attributes:
        device (str): device name to target by API call
        name (str): object name
        adm_usr (str): admin user
        adm_pass (list[str]): admin password
        app_ver (str): App DB version
        av_ver (str): Anti-Virus DB version
        checksum (str): Configuration checksum
        conf_status (CONF_STATUS): Configuration status
        desc (str): Device description
        ha_group_id (int): HA group ID
        ha_group_name (str): HA group Name
        hostname (str): hostname
        ip (str): Device IP address
        meta_fields (dict): Meta fields data
        mgmt_if (str): management interface name
        mgmt_mode (MGMT_MODE): Management mode of the device
        mgmt_uuid (str):
        mgt_vdom (str): management VDOM
        mr (int): OS minor version
        os_type (OS_TYPE): OS type of the device
        os_ver (OS_VER): OS major version
        patch (int): OS patch version
        psk (str): pre-shared secret
        sn (str): Serial number of the device
        version (int):
        platform_str (str): platform name (device model)
        vdom (list[VDOM]): VDOM list
        ha_slave: Optional[List[HASlave]]
    """

    # internal attributes
    _url = "/dvmdb/{scope}/device/{device}"
    _master_keys = {"device": "name"}
    # URL attributes
    # device: Optional[str] = Field(None, exclude=True, description="Assigned device")
    # api attributes
    adm_usr: str | None = Field(None, max_length=36)
    adm_pass: str | list[str] | None = Field(None, max_length=128)
    app_ver: str | None = Field(None, description="App DB version", exclude=True)
    assignment_info: list[dict[str, str]] | None = Field(
        None,
        validation_alias=AliasChoices("assignment info", "assignment_info"),
        serialization_alias="assignment info",
        exclude=True,
    )
    av_ver: str | None = Field(None, description="Anti-Virus DB", exclude=True)
    checksum: str | None = Field(None, exclude=True)
    conf_status: CONF_STATUS | None = Field(None, exclude=True)
    conn_mode: CONN_MODE | None = Field(None, exclude=True)
    conn_status: CONN_STATUS | None = Field(None, exclude=True)
    desc: str | None = None
    ha_group_id: int | None = None
    ha_group_name: str | None = None
    hostname: str | None = None
    ip: str | None = None
    meta_fields: dict[str, str] | None = Field(
        None, validation_alias=AliasChoices("meta fields", "meta_fields"), serialization_alias="meta fields"
    )
    mgmt_if: str | None = None
    mgmt_mode: MGMT_MODE | None = None
    mgmt_uuid: str | None = None
    mgt_vdom: str | None = None
    mr: int | None = Field(None, description="Minor release no")
    name: str | None = Field(None, pattern=r"[\w-]{1,36}")  # master key, mandatory
    os_type: OS_TYPE | None = None
    os_ver: OS_VER | None = Field(None, description="Major release no")
    patch: int | None = Field(None, description="Patch release no")
    psk: str | None = None
    version: int | None = None
    platform_str: str | None = None
    sn: str | None = Field(None, description="Serial number")
    # sub objects:
    vdom: list[VDOM] | None = Field(None, exclude=True)
    ha_slave: list[HASlave] | None = None

    @field_validator("ip")
    def validate_ip(cls, v):
        """validate input but still represent the string"""
        if v:
            assert IPvAnyAddress(v)
        return v

    @field_validator("mgmt_mode", mode="before")
    def validate_mgmt_mode(cls, v):
        """ensure using text variant"""
        return MGMT_MODE.__dict__.get("__args__")[v] if isinstance(v, int) else v

    @field_validator("os_type", mode="before")
    def validate_os_type(cls, v):
        """ensure using text variant"""
        return OS_TYPE.__dict__.get("__args__")[v] if isinstance(v, int) else v

    @field_validator("os_ver", mode="before")
    def validate_os_ver(cls, v):
        """ensure using text variant"""
        return OS_VER.__dict__.get("__args__")[v] if isinstance(v, int) else v

    @field_validator("conf_status", mode="before")
    def validate_conf_status(cls, v) -> CONF_STATUS:
        """ensure using text variant"""
        return CONF_STATUS.__dict__.get("__args__")[v] if isinstance(v, int) else v

    @field_validator("conn_mode", mode="before")
    def validate_conn_mode(cls, v) -> CONN_MODE:
        """ensure using text variant"""
        return CONN_MODE.__dict__.get("__args__")[v] if isinstance(v, int) else v

    @field_validator("conn_status", mode="before")
    def validate_conn_type(cls, v) -> CONN_STATUS:
        """ensure using text variant"""
        return CONN_STATUS.__dict__.get("__args__")[v] if isinstance(v, int) else v

    def get_vdom_scope(self, vdom: str) -> Scope | None:
        """Get Scope for a VDOM to be used by filters

        Returns:
            (Scope or None): The scope for the given VDOM
        """
        if vdom in (s_vdom.name for s_vdom in self.vdom):
            return Scope(name=self.name, vdom=vdom)
        return None


class ADOM(FMGObject):
    """ADOM object

    Attributes:
        create_time:
        desc:
        flags:
        log_db_retention_hours:
        log_disk_quota:
        log_disk_quota_alert_thres:
        log_disk_quota_split_ratio:
        log_file_retention_hours:
        meta_fields:
        mig_mr:
        mig_os_ver:
        mode:
        mr:
        name:
        os_ver:
        restricted_prds:
        state:
        uuid:
        workspace_mode:
    """

    # internal attributes
    _url = "/dvmdb/adom/{adom}"
    _master_keys = {"adom": "name"}
    # API attributes
    create_time: int | None = None
    desc: str | None = None
    flags: ADOM_FLAGS | list[ADOM_FLAGS] | None = None
    log_db_retention_hours: int | None = None
    log_disk_quota: int | None = None
    log_disk_quota_alert_thres: int | None = None
    log_disk_quota_split_ratio: int | None = None
    log_file_retention_hours: int | None = None
    meta_fields: dict[str, str] | None = Field(
        None, validation_alias=AliasChoices("meta fields", "meta_fields"), serialization_alias="meta fields"
    )
    mig_mr: int | None = None
    mig_os_ver: OS_VER | None = None
    mode: ADOM_MODE | None = None
    mr: int | None = None
    name: str | None = None
    os_ver: OS_VER | None = None
    restricted_prds: ADOM_RESTRICTED_PRDS | None = None
    state: int | None = None
    uuid: str | None = None
    workspace_mode: int | None = None
