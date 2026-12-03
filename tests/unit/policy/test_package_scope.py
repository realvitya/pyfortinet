"""Policy package schema and member-table operations, without a live device."""

import json

import pytest
from pydantic import ValidationError

from pyfortinet.exceptions import FMGInvalidURL, FMGNotAssignedException
from pyfortinet.fmg_api.common import Scope
from pyfortinet.fmg_api.policy import PackageSettings, PolicyPackage
from tests.unit.conftest import resolve


@pytest.mark.parametrize("key", ["scope member", "scope_member"])
@pytest.mark.parametrize("members", [None, [], [{"name": "branch", "vdom": "root"}]])
def test_scope_member_round_trip(key, members):
    package = PolicyPackage(**{key: members})
    payload = json.loads(package.model_dump_json(by_alias=True, exclude_none=True))
    assert "scope_member" not in payload
    if members is None:
        assert "scope member" not in payload
    else:
        assert payload["scope member"] == members
        assert package.scope_member == [Scope(**item) for item in members]


def test_folder_contains_typed_packages_and_nested_members():
    folder = PolicyPackage.model_validate(
        {
            "name": "folder",
            "type": "folder",
            "subobj": [
                {
                    "name": "nested",
                    "type": "folder",
                    "subobj": [{"name": "branch", "scope member": [{"name": "fw", "vdom": "root"}]}],
                }
            ],
        }
    )
    package = folder.subobj[0].subobj[0]
    assert isinstance(package, PolicyPackage)
    assert package.scope_member == [Scope(name="fw", vdom="root")]
    assert folder.model_dump(by_alias=True)["subobj"][0]["subobj"][0]["scope member"][0]["name"] == "fw"


@pytest.mark.parametrize("key", ["ssl-ssh-profile", "ssl_ssh_profile"])
@pytest.mark.parametrize("value", ["inspection", ["inspection"], [], None])
def test_ssl_ssh_profile_uses_array_and_api_alias(key, value):
    settings = PackageSettings(**{key: value})
    expected = [value] if isinstance(value, str) else value
    assert settings.model_dump(by_alias=True)["ssl-ssh-profile"] == expected


@pytest.mark.parametrize("method", ["add", "set", "update", "delete", "unset"])
@pytest.mark.parametrize("scope", [None, "other", "global"])
def test_member_operation(client, post, method, scope):
    post.return_value = {"status": {"code": 0}}
    package = PolicyPackage(name="folder/branch", fmg=client, fmg_scope=scope)
    members = [Scope(name="fw", vdom="root"), {"name": "group"}]
    operation = getattr(package, f"{method}_scope_members")
    response = resolve(operation() if method == "unset" else operation(members))
    assert response.success
    request = post.call_args.kwargs["request"]
    expected_scope = "global" if scope == "global" else f"adom/{scope or 'root'}"
    expected = {"url": f"/pm/pkg/{expected_scope}/folder/branch/scope member"}
    if method != "unset":
        expected["data"] = [{"name": "fw", "vdom": "root"}, {"name": "group"}]
    assert request["method"] == method
    assert request["params"] == [expected]
    # Replies contain operation status, so the local member list awaits refresh.
    assert package.scope_member is None


def test_empty_member_list_is_sent(client, post):
    post.return_value = {"status": {"code": 0}}
    resolve(PolicyPackage(name="branch", fmg=client).set_scope_members([]))
    assert post.call_args.kwargs["request"]["params"][0]["data"] == []


def test_member_operations_require_assigned_client():
    with pytest.raises(FMGNotAssignedException):
        PolicyPackage(name="branch").add_scope_members([Scope(name="fw")])


def test_member_operations_require_package_name(client, post):
    with pytest.raises(FMGInvalidURL):
        PolicyPackage(fmg=client).unset_scope_members()
    post.assert_not_called()


@pytest.mark.parametrize("members", [None, [{"vdom": "root"}], ["fw"]])
def test_invalid_members_are_rejected_before_transport(client, post, members):
    with pytest.raises(ValidationError):
        PolicyPackage(name="branch", fmg=client).add_scope_members(members)
    post.assert_not_called()


def test_get_loads_members_and_binds_package(client, post):
    post.return_value = {"data": {"name": "branch", "scope member": [{"name": "fw", "vdom": "root"}]}}
    package = resolve(client.get(PolicyPackage(name="branch"), scope="other")).first()
    assert package.scope_member == [Scope(name="fw", vdom="root")]
    client.adom = "changed"
    post.return_value = {"status": {"code": 0}}
    assert resolve(package.delete_scope_members(package.scope_member)).success
    assert post.call_args.kwargs["request"]["params"] == [
        {"url": "/pm/pkg/adom/other/branch/scope member", "data": [{"name": "fw", "vdom": "root"}]}
    ]


def test_package_write_uses_member_alias(client, post):
    post.return_value = {"status": {"code": 0}}
    resolve(client.add(PolicyPackage(name="branch", scope_member=[Scope(name="fw", vdom="root")])))
    params = post.call_args.kwargs["request"]["params"][0]
    assert params["url"] == "/pm/pkg/adom/root"
    assert params["data"]["scope member"] == [{"name": "fw", "vdom": "root"}]
    assert "scope_member" not in params["data"]
