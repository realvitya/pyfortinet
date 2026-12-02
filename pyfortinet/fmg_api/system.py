"""System objects"""

from ipaddress import IPv4Interface
from typing import Literal, Union

from pydantic import AliasChoices, Field, field_serializer, field_validator

from pyfortinet.fmg_api import FMGObject, _system_interface
from pyfortinet.fmg_api.dvmdb import VDOM, Device

ALLOW_ACCESS_TYPE = Literal[
    "https",
    "ping",
    "ssh",
    "snmp",
    "http",
    "telnet",
    "fgfm",
    "auto-ipsec",
    "radius-acct",
    "probe-response",
    "capwap",
    "dnp",
    "ftm",
    "fabric",
    "speed-test",
    "icond",
]
ENABLE_DISABLE = Literal["disable", "enable"]
INTERFACE_BFD_TYPE = Literal["global", "enable", "disable"]
INTERFACE_MODE_TYPE = Literal["static", "dhcp", "pppoe", "pppoa", "ipoa", "eoa"]
INTERFACE_SPEED_TYPE = Literal[
    "auto",
    "10full",
    "10half",
    "100full",
    "100half",
    "1000full",
    "1000half",
    "10000full",
    "1000auto",
    "10000auto",
    "40000full",
    "100Gfull",
    "25000full",
    "50000full",
    "40000auto",
    "25000auto",
    "100Gauto",
    "2500auto",
    "400Gfull",
    "400Gauto",
    "5000auto",
    "50000auto",
    "200Gfull",
    "200Gauto",
    "100auto",
]
INTERFACE_STATUS_TYPE = Literal["down", "up"]
INTERFACE_STPFORWARD_MODE_TYPE = Literal["rpl-all-ext-id", "rpl-bridge-ext-id", "rpl-nothing"]
INTERFACE_ROLE_TYPE = Literal["lan", "wan", "dmz", "undefined"]
INTERFACE_TYPE_TYPE = Literal[
    "physical",
    "vlan",
    "aggregate",
    "redundant",
    "tunnel",
    "wireless",
    "vdom-link",
    "loopback",
    "switch",
    "hard-switch",
    "hdlc",
    "vap-switch",
    "wl-mesh",
    "fortilink",
    "switch-vlan",
    "fctrl-trunk",
    "tdm",
    "fext-wan",
    "vxlan",
    "emac-vlan",
    "geneve",
    "ssl",
    "lan-extension",
]
INTERFACE_VLAN_PROTO_TYPE = Literal["8021q", "8021ad"]
LACP_MODE_TYPE = Literal["static", "passive", "active"]
LACP_SPEED_TYPE = Literal["slow", "fast"]
LLDP_MODE_TYPE = Literal["disable", "enable", "vdom"]
PERMIT_DENY = Literal["deny", "allow"]
SMS_SERVER = Literal["fortiguard", "custom"]
TWO_FACTOR = Literal["disable", "fortitoken", "email", "sms", "fortitoken-cloud"]
TWO_FACTOR_AUTH = Literal["fortitoken", "email", "sms"]
TWO_FACTOR_NOTIFY = Literal["email", "sms"]


class DeviceInterface(_system_interface.InterfaceFields, FMGObject):
    """Interface object

    Attributes:
        ac_name: PPPoE server name
        aggregate:
        aggregate_type: Type of aggregation
        algorithm: Frame distribution algorithm
        alias: Alias will be displayed with the interface name to make it easier to distinguish
        allowaccess: Permitted types of management access to this interface
        annex:
        ap_discover: Enable/disable automatic registration of unknown FortiAP devices
        arpforward: Enable/disable ARP forwarding
        atm_protocol: ATM protocol
        auth_cert: HTTPS server certificate
        auth_portal_addr: Address of captive portal.
        auth_type: PPP authentication type to use
        auto_auth_extension_device:
            Enable/disable automatic authorization of dedicated Fortinet extension device on this interface.
        bandwidth_measure_time: Bandwidth measure time
        bfd: Bidirectional Forwarding Detection (BFD) settings
        bfd_desired_min_tx: BFD desired minimal transmit interval
        bfd_detect_mult: BFD detection multiplier
        bfd_required_min_rx: BFD required minimal receive interval
        broadcast_forticlient_discovery:
        broadcast_forward: Enable/disable broadcast forwarding

        interface: Specify interface for operation (URL var)
        color:
    """

    _url = "/pm/config/device/{device}/global/system/interface/{fmg_interface}"
    _master_keys = {"fmg_interface": "name"}
    # URL fields
    device: str | None = Field(None, exclude=True)
    fmg_interface: str | None = Field(None, exclude=True)
    # API fields
    alias: str | None = None
    allowaccess: ALLOW_ACCESS_TYPE | list[ALLOW_ACCESS_TYPE] | None = None
    arpforward: ENABLE_DISABLE | None = None
    bfd: INTERFACE_BFD_TYPE | None = None
    broadcast_forward: ENABLE_DISABLE | None = Field(
        None,
        validation_alias=AliasChoices("broadcast-forward", "broadcast_forward"),
        serialization_alias="broadcast-forward",
    )
    description: str | None = None
    devindex: int | None = None
    fortilink: ENABLE_DISABLE | None = None
    icmp_accept_redirect: ENABLE_DISABLE | None = Field(
        None,
        validation_alias=AliasChoices("icmp-accept-redirect", "icmp_accept_redirect"),
        serialization_alias="icmp-accept-redirect",
    )
    icmp_send_redirect: ENABLE_DISABLE | None = Field(
        None,
        validation_alias=AliasChoices("icmp-send-redirect", "icmp_send_redirect"),
        serialization_alias="icmp-send-redirect",
    )

    interface: Union["DeviceInterface", list["DeviceInterface"], str | list[str]] | None = None
    ip: str | list | None = None
    ipmac: ENABLE_DISABLE | None = None
    lacp_ha_secondary: ENABLE_DISABLE | None = Field(
        None,
        validation_alias=AliasChoices("lacp-ha-secondary", "lacp_ha_secondary"),
        serialization_alias="lacp-ha-secondary",
    )
    lacp_mode: LACP_MODE_TYPE | None = Field(
        None, validation_alias=AliasChoices("lacp-mode", "lacp_mode"), serialization_alias="lacp-mode"
    )
    lacp_speed: LACP_SPEED_TYPE | None = Field(
        None, validation_alias=AliasChoices("lacp-speed", "lacp_speed"), serialization_alias="lacp-speed"
    )
    lldp_network_policy: str | list[str] | None = Field(
        None,
        validation_alias=AliasChoices("lldp-network-policy", "lldp_network_policy"),
        serialization_alias="lldp-network-policy",
    )
    lldp_reception: LLDP_MODE_TYPE | None = Field(
        None, validation_alias=AliasChoices("lldp-reception", "lldp_reception"), serialization_alias="lldp-reception"
    )
    lldp_transmission: LLDP_MODE_TYPE | None = Field(
        None,
        validation_alias=AliasChoices("lldp-transmission", "lldp_transmission"),
        serialization_alias="lldp-transmission",
    )
    macaddr: str | None = None
    management_ip: str | list | None = Field(
        None, validation_alias=AliasChoices("management-ip", "management_ip"), serialization_alias="management-ip"
    )
    member: list[str] | None = None
    mode: INTERFACE_MODE_TYPE | None = None
    mtu: int | None = None
    mtu_override: ENABLE_DISABLE | None = Field(
        None, validation_alias=AliasChoices("mtu-override", "mtu_override"), serialization_alias="mtu-override"
    )
    name: str | None = None
    role: INTERFACE_ROLE_TYPE | None = None
    secondary_IP: ENABLE_DISABLE | None = Field(
        None, validation_alias=AliasChoices("secondary-IP", "secondary_IP"), serialization_alias="secondary-IP"
    )
    secondaryip: str | list[str] | list[_system_interface.InterfaceSecondaryip] | None = None
    speed: INTERFACE_SPEED_TYPE | None = None
    src_check: ENABLE_DISABLE | None = Field(
        None, validation_alias=AliasChoices("src-check", "src_check"), serialization_alias="src-check"
    )
    status: INTERFACE_STATUS_TYPE | None = None
    stpforward: ENABLE_DISABLE | None = None
    stpforward_mode: INTERFACE_STPFORWARD_MODE_TYPE | None = Field(
        None,
        validation_alias=AliasChoices("stpforward-mode", "stpforward_mode"),
        serialization_alias="stpforward-mode",
    )
    tcp_mss: int | None = Field(
        None, validation_alias=AliasChoices("tcp-mss", "tcp_mss"), serialization_alias="tcp-mss"
    )
    type: INTERFACE_TYPE_TYPE | None = None
    vdom: str | VDOM | list[str | VDOM] | None = None
    vindex: int | None = None
    vlan_protocol: INTERFACE_VLAN_PROTO_TYPE | None = Field(
        None,
        validation_alias=AliasChoices("vlan-protocol", "vlan_protocol"),
        serialization_alias="vlan-protocol",
    )
    vlanid: int | None = None
    vrf: int | None = Field(None, ge=0)
    vrrp: str | list[_system_interface.InterfaceVrrp] | None = None
    vrrp_virtual_mac: ENABLE_DISABLE | None = Field(
        None,
        validation_alias=AliasChoices("vrrp-virtual-mac", "vrrp_virtual_mac"),
        serialization_alias="vrrp-virtual-mac",
    )
    weight: int | None = None

    def get_url(self, method="get") -> str:
        if self.device is None:
            raise ValueError("Device parameter must be set!")
        return super().get_url(method)

    @field_validator(
        "arpforward",
        "broadcast_forward",
        "icmp_accept_redirect",
        "icmp_send_redirect",
        "ipmac",
        "lacp_ha_secondary",
        "mtu_override",
        "secondary_IP",
        "src_check",
        "stpforward",
        "vrrp_virtual_mac",
        mode="before",
    )
    def validate_allow_routing(cls, v) -> ENABLE_DISABLE:
        return ENABLE_DISABLE.__dict__.get("__args__")[v] if isinstance(v, int) else v

    @field_validator("vdom", mode="before")
    def validate_vdom(cls, vdom) -> list[str] | None:
        if vdom is None:
            return vdom
        if isinstance(vdom, str):
            return [vdom]
        if isinstance(vdom, VDOM):
            return [vdom.name]
        if isinstance(vdom, list):
            if vdom and isinstance(vdom[0], str):
                return vdom
            if vdom and isinstance(vdom[0], VDOM):
                return [data.name for data in vdom]
            if not vdom:
                return vdom
        raise ValueError(f"Invalid vdom data {vdom}")

    @field_validator("ip", "management_ip")
    def standardize_subnet(cls, v):
        """validator: x.x.x.x/y.y.y.y -> x.x.x.x/y

        API use this list form: ["1.2.3.4", "255.255.255.0"]
        Human use this form: "1.2.3.4/24"
        """
        if v is None:
            return None
        if isinstance(v, list):
            return IPv4Interface("/".join(v)).compressed
        else:
            return IPv4Interface(v).compressed

    @field_validator("secondaryip")
    def standardize_secondaryip(cls, value):
        """Accept schema subtable rows as well as the legacy address shorthand."""
        if value is None:
            return value
        if isinstance(value, list) and all(isinstance(row, _system_interface.InterfaceSecondaryip) for row in value):
            return value
        return cls.standardize_subnet(value)

    @field_validator("interface", mode="before")
    def validate_interface(cls, v) -> list[str]:
        if v is None:
            return None
        if isinstance(v, str):
            return [v]
        if isinstance(v, DeviceInterface):
            return [v.name]
        if isinstance(v, list):
            if v and isinstance(v[0], str):
                return v
            elif v and isinstance(v[0], DeviceInterface):
                return [device.name for device in v]
            return []
        raise ValueError(f"Invalid interface data {v}")


class DeviceZone(FMGObject):
    """Device zone"""

    _url = "/pm/config/device/{device}/vdom/{vdom}/system/zone/{zone}"
    _master_keys = {"zone": "name"}
    # URL fields
    device: str | Device | None = Field(None, exclude=True)
    vdom: str | VDOM | None = Field("root", exclude=True)
    # API fields
    oid: int | None = Field(None, exclude=True)
    tagging: str | list[str] | list[_system_interface.InterfaceTagging] | None = None
    name: str | None = None
    intrazone: PERMIT_DENY | None = None
    interface: list[str | DeviceInterface] | None = None
    description: str | None = None

    def get_url(self, method="get") -> str:
        if not self.device:
            raise ValueError("Device parameter must be set!")
        target = self.model_copy(
            update={
                "device": self.device.name if isinstance(self.device, Device) else self.device,
                "vdom": self.vdom.name if isinstance(self.vdom, VDOM) else self.vdom,
            }
        )
        return FMGObject.get_url(target, method)

    @field_validator("interface", mode="before")
    def validate_interface(cls, v) -> list[str]:
        if v is None:
            return None
        if isinstance(v, str):
            return [v]
        if isinstance(v, DeviceInterface):
            return [v.name]
        if isinstance(v, list):
            if v and isinstance(v[0], str):
                return v
            elif v and isinstance(v[0], DeviceInterface):
                return [device.name for device in v]
            return []
        raise ValueError(f"Invalid interface data {v}")


class SystemAdmin(FMGObject):
    """System administrator

    Attributes:
        accprofile:
        accprofile-override:
        allow-remove-admin-session:
        comments:
        email-to (str): This administrator's email address.
        force-password-change (str): Enable/disable force password change on next login.
        fortitoken (str): This administrator's FortiToken serial number.
        guest-auth (str): Enable/disable guest authentication.
        guest-lang (str): Guest management portal language.
        guest-usergroups: Select guest user groups.
        gui-default-dashboard-template: The default dashboard template.
        gui-ignore-invalid-signature-version (str): FortiOS image build version to ignore invalid signature warning for.
        gui-ignore-release-overview-version (str): FortiOS version to ignore release overview prompt for.
        history0 (list(str)):
        history1 (list(str)):
        ip6-trusthost1 (str): Any IPv6 address from which the administrator can connect to the FortiGate unit.
                              Default allows access from any IPv6 address.
        ip6-trusthost2 (str): Any IPv6 address from which the administrator can connect to the FortiGate unit.
                              Default allows access from any IPv6 address.
        ip6-trusthost3 (str): Any IPv6 address from which the administrator can connect to the FortiGate unit.
                              Default allows access from any IPv6 address.
        ip6-trusthost4 (str): Any IPv6 address from which the administrator can connect to the FortiGate unit.
                              Default allows access from any IPv6 address.
        ip6-trusthost5 (str): Any IPv6 address from which the administrator can connect to the FortiGate unit.
                              Default allows access from any IPv6 address.
        ip6-trusthost6 (str): Any IPv6 address from which the administrator can connect to the FortiGate unit.
                              Default allows access from any IPv6 address.
        ip6-trusthost7 (str): Any IPv6 address from which the administrator can connect to the FortiGate unit.
                              Default allows access from any IPv6 address.
        ip6-trusthost8 (str): Any IPv6 address from which the administrator can connect to the FortiGate unit.
                              Default allows access from any IPv6 address.
        ip6-trusthost9 (str): Any IPv6 address from which the administrator can connect to the FortiGate unit.
                              Default allows access from any IPv6 address.
        ip6-trusthost10 (str): Any IPv6 address from which the administrator can connect to the FortiGate unit.
                              Default allows access from any IPv6 address.
        name (str): Username.
        password (str): Admin user password.
        password-expire (str): Password expire time.
        peer-auth: Set to enable peer certificate authentication (for HTTPS admin access).
        peer-group: Name of peer group defined under config user group which has PKI members. Used for peer certificate
                    authentication (for HTTPS admin access).
        radius-vdom-override:
        remote-auth (str): Enable/disable authentication using a remote RADIUS, LDAP, or TACACS+ server.
        remote-group: User group name used for remote auth.
        schedule: Firewall schedule used to restrict when the administrator can log in. No schedule means no
                  restrictions.
        sms-custom-server: Custom SMS server to send SMS messages to.
        sms-phone: Phone number on which the administrator receives SMS messages.
        sms-server: Send SMS messages using the FortiGuard SMS server or a custom server.
        ssh-certificate: Select the certificate to be used by the FortiGate for authentication with an SSH client.
        ssh-public-key1: Public key of an SSH client. The client is authenticated without being asked for credentials.
                         Create the public-private key pair in the SSH client application.
        ssh-public-key2: Public key of an SSH client. The client is authenticated without being asked for credentials.
                         Create the public-private key pair in the SSH client application.
        ssh-public-key3: Public key of an SSH client. The client is authenticated without being asked for credentials.
                         Create the public-private key pair in the SSH client application.
        trusthost1: Any IPv4 address or subnet address and netmask from which the administrator can connect to the
                    FortiGate unit. Default allows access from any IPv4 address.
        trusthost2: Any IPv4 address or subnet address and netmask from which the administrator can connect to the
                    FortiGate unit. Default allows access from any IPv4 address.
        trusthost3: Any IPv4 address or subnet address and netmask from which the administrator can connect to the
                    FortiGate unit. Default allows access from any IPv4 address.
        trusthost4: Any IPv4 address or subnet address and netmask from which the administrator can connect to the
                    FortiGate unit. Default allows access from any IPv4 address.
        trusthost5: Any IPv4 address or subnet address and netmask from which the administrator can connect to the
                    FortiGate unit. Default allows access from any IPv4 address.
        trusthost6: Any IPv4 address or subnet address and netmask from which the administrator can connect to the
                    FortiGate unit. Default allows access from any IPv4 address.
        trusthost7: Any IPv4 address or subnet address and netmask from which the administrator can connect to the
                    FortiGate unit. Default allows access from any IPv4 address.
        trusthost8: Any IPv4 address or subnet address and netmask from which the administrator can connect to the
                    FortiGate unit. Default allows access from any IPv4 address.
        trusthost9: Any IPv4 address or subnet address and netmask from which the administrator can connect to the
                    FortiGate unit. Default allows access from any IPv4 address.
        trusthost10: Any IPv4 address or subnet address and netmask from which the administrator can connect to the
                    FortiGate unit. Default allows access from any IPv4 address.
        two-factor: Enable/disable two-factor authentication.
        two-factor-authentication: Authentication method by FortiToken Cloud.
        two-factor-notification: Notification method for user activation by FortiToken Cloud.
        vdom: Virtual domain(s) that the administrator can access.
        vdom-override: Enable to use the names of VDOMs provided by the remote authentication server to control the
                       VDOMs that this administrator can access.
        wildcard: Enable/disable wildcard RADIUS authentication.
    """

    _url = "/pm/config/device/{device}/global/system/admin/{admin}"
    _master_keys = {"admin": "name", "device": "device"}
    # URL fields
    device: str | None = Field(None, exclude=True)
    admin: str | None = Field(None, exclude=True)
    # API fields
    accprofile: str | list[str] | None = None
    accprofile_override: ENABLE_DISABLE | None = Field(
        None,
        validation_alias=AliasChoices("accprofile-override", "accprofile_override"),
        serialization_alias="accprofile-override",
    )

    allow_remove_admin_session: ENABLE_DISABLE | None = Field(
        None,
        validation_alias=AliasChoices("allow-remove-admin-session", "allow_remove_admin_session"),
        serialization_alias="allow-remove-admin-session",
    )
    comments: str | None = None
    email_to: str | None = Field(
        None,
        validation_alias=AliasChoices("email-to", "email_to"),
        serialization_alias="email-to",
    )
    force_password_change: ENABLE_DISABLE | None = Field(
        None,
        validation_alias=AliasChoices("force-password-change", "force_password_change"),
        serialization_alias="force-password-change",
    )
    fortitoken: str | list[str] | None = None  # TODO: implement FORTITOKEN model
    guest_auth: ENABLE_DISABLE | None = Field(
        None,
        validation_alias=AliasChoices("guest-auth", "guest_auth"),
        serialization_alias="guest-auth",
    )
    guest_lang: str | list[str] | None = Field(  # TODO: implement GUESTLANG model
        None,
        validation_alias=AliasChoices("guest-lang", "guest_lang"),
        serialization_alias="guest-lang",
    )
    guest_usergroups: str | list[str] | None = Field(  # TODO: implement GUEST_USERGROUPS
        None,
        validation_alias=AliasChoices("guest-usergroups", "guest_usergroups"),
        serialization_alias="guest-usergroups",
    )
    gui_default_dashboard_template: str | None = Field(
        None,
        validation_alias=AliasChoices("gui-default-dashboard-template", "gui_default_dashboard_template"),
        serialization_alias="gui-default-dashboard-template",
    )
    gui_ignore_invalid_signature_version: str | None = Field(
        None,
        validation_alias=AliasChoices("gui-ignore-invalid-signature-version", "gui_ignore_invalid_signature_version"),
        serialization_alias="gui-ignore-invalid-signature-version",
    )
    gui_ignore_release_overview_version: str | None = Field(
        None,
        validation_alias=AliasChoices("gui-ignore-release-overview-version", "gui_ignore_release_overview_version"),
        serialization_alias="gui-ignore-release-overview-version",
    )
    history0: str | list[str] | None = None
    history1: str | list[str] | None = None
    ip6_trusthost1: str | None = Field(
        None,
        validation_alias=AliasChoices("ip6-trusthost1", "ip6_trusthost1"),
        serialization_alias="ip6-trusthost1",
    )
    ip6_trusthost2: str | None = Field(
        None,
        validation_alias=AliasChoices("ip6-trusthost2", "ip6_trusthost2"),
        serialization_alias="ip6-trusthost2",
    )
    ip6_trusthost3: str | None = Field(
        None,
        validation_alias=AliasChoices("ip6-trusthost3", "ip6_trusthost3"),
        serialization_alias="ip6-trusthost3",
    )
    ip6_trusthost4: str | None = Field(
        None,
        validation_alias=AliasChoices("ip6-trusthost4", "ip6_trusthost4"),
        serialization_alias="ip6-trusthost4",
    )
    ip6_trusthost5: str | None = Field(
        None,
        validation_alias=AliasChoices("ip6-trusthost5", "ip6_trusthost5"),
        serialization_alias="ip6-trusthost5",
    )
    ip6_trusthost6: str | None = Field(
        None,
        validation_alias=AliasChoices("ip6-trusthost6", "ip6_trusthost6"),
        serialization_alias="ip6-trusthost6",
    )
    ip6_trusthost7: str | None = Field(
        None,
        validation_alias=AliasChoices("ip6-trusthost7", "ip6_trusthost7"),
        serialization_alias="ip6-trusthost7",
    )
    ip6_trusthost8: str | None = Field(
        None,
        validation_alias=AliasChoices("ip6-trusthost8", "ip6_trusthost8"),
        serialization_alias="ip6-trusthost8",
    )
    ip6_trusthost9: str | None = Field(
        None,
        validation_alias=AliasChoices("ip6-trusthost9", "ip6_trusthost9"),
        serialization_alias="ip6-trusthost9",
    )
    ip6_trusthost10: str | None = Field(
        None,
        validation_alias=AliasChoices("ip6-trusthost10", "ip6_trusthost10"),
        serialization_alias="ip6-trusthost10",
    )
    name: str | None = None
    old_password: str | list[str] | None = Field(
        None,
        validation_alias=AliasChoices("old-password", "old_password"),
        serialization_alias="old-password",
        repr=False,
        description="Admin user old password.",
    )
    password: str | list[str] | None = None
    password_expire: str | list[str] | None = Field(
        None,
        validation_alias=AliasChoices("password-expire", "password_expire"),
        serialization_alias="password-expire",
    )
    peer_auth: ENABLE_DISABLE | None = Field(
        None,
        validation_alias=AliasChoices("peer-auth", "peer_auth"),
        serialization_alias="peer-auth",
    )
    peer_group: str | list[str] | None = Field(
        None,
        validation_alias=AliasChoices("peer-group", "peer_group"),
        serialization_alias="peer-group",
    )
    radius_vdom_override: ENABLE_DISABLE | None = Field(
        None,
        validation_alias=AliasChoices("radius-vdom-override", "radius_vdom_override"),
        serialization_alias="radius-vdom-override",
    )
    remote_auth: ENABLE_DISABLE | None = Field(
        None,
        validation_alias=AliasChoices("remote-auth", "remote_auth"),
        serialization_alias="remote-auth",
    )
    remote_group: str | list[str] | None = Field(  # TODO: implement REMOTE_USERGROUP
        None,
        validation_alias=AliasChoices("remote-group", "remote_group"),
        serialization_alias="remote-group",
    )
    schedule: str | None = None  # might need some research if we could do validation
    sms_custom_server: str | list[str] | None = Field(
        None,
        validation_alias=AliasChoices("sms-custom-server", "sms_custom_server"),
        serialization_alias="sms-custom-server",
    )
    sms_phone: str | None = Field(
        None,
        validation_alias=AliasChoices("sms-phone", "sms_phone"),
        serialization_alias="sms-phone",
    )
    sms_server: SMS_SERVER | None = Field(
        None,
        validation_alias=AliasChoices("sms-server", "sms_server"),
        serialization_alias="sms-server",
    )
    ssh_certificate: str | list[str] | None = Field(  # TODO: implement SSH_CERTIFICATE model
        None,
        validation_alias=AliasChoices("ssh-certificate", "ssh_certificate"),
        serialization_alias="ssh-certificate",
    )
    ssh_public_key1: str | None = Field(
        None,
        validation_alias=AliasChoices("ssh-public-key1", "ssh_public_key1"),
        serialization_alias="ssh-public-key1",
    )
    ssh_public_key2: str | None = Field(
        None,
        validation_alias=AliasChoices("ssh-public-key2", "ssh_public_key2"),
        serialization_alias="ssh-public-key2",
    )
    ssh_public_key3: str | None = Field(
        None,
        validation_alias=AliasChoices("ssh-public-key3", "ssh_public_key3"),
        serialization_alias="ssh-public-key3",
    )
    trusthost1: str | list[str] | None = None
    trusthost2: str | list[str] | None = None
    trusthost3: str | list[str] | None = None
    trusthost4: str | list[str] | None = None
    trusthost5: str | list[str] | None = None
    trusthost6: str | list[str] | None = None
    trusthost7: str | list[str] | None = None
    trusthost8: str | list[str] | None = None
    trusthost9: str | list[str] | None = None
    trusthost10: str | list[str] | None = None
    two_factor: TWO_FACTOR | None = Field(
        None,
        validation_alias=AliasChoices("two-factor", "two_factor"),
        serialization_alias="two-factor",
    )
    two_factor_authentication: TWO_FACTOR_AUTH | None = Field(
        None,
        validation_alias=AliasChoices("two-factor-authentication", "two_factor_authentication"),
        serialization_alias="two-factor-authentication",
    )
    two_factor_notification: TWO_FACTOR_NOTIFY | None = Field(
        None,
        validation_alias=AliasChoices("two-factor-notification", "two_factor_notification"),
        serialization_alias="two-factor-notification",
    )
    vdom: str | VDOM | list[str | VDOM] | None = None
    vdom_override: ENABLE_DISABLE | None = Field(
        None,
        validation_alias=AliasChoices("vdom-override", "vdom_override"),
        serialization_alias="vdom-override",
    )
    wildcard: ENABLE_DISABLE | None = None

    @field_serializer("vdom", when_used="unless-none")
    def serialize_vdom(self, value: str | VDOM | list[str | VDOM]) -> list[str]:
        """Serialize the schema's VDOM name array, including object-reference inputs."""
        values = value if isinstance(value, list) else [value]
        return [item.name if isinstance(item, VDOM) else item for item in values]

    def get_url(self, method="get"):
        if not self.device:
            raise ValueError("Please specify `device` field or assign object to FMG!")
        return super().get_url(method)
