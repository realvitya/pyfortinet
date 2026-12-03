"""Profile reference arrays from the supplied FMG 7.6.7 / FortiOS 7.4 schema."""

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from pyfortinet.fmg_api.policy import Policy
from tests.unit.conftest import resolve

REFERENCE = json.loads((Path(__file__).parents[1] / "fixtures" / "policy_profile_schema.json").read_text())
PROFILES = REFERENCE["properties"]


@pytest.mark.parametrize("api_name", PROFILES)
@pytest.mark.parametrize("python_name", [False, True], ids=["api-alias", "python-name"])
@pytest.mark.parametrize("value", [None, [], ["example"], ["first", "second"], "example"])
def test_profile_reference_round_trip(api_name, python_name, value):
    schema = PROFILES[api_name]
    assert schema["type"] == "array"
    assert schema["items"]["type"] == "string"
    field_name = api_name.replace("-", "_")
    obj = Policy(**{field_name if python_name else api_name: value})
    expected = [value] if isinstance(value, str) else value
    assert getattr(obj, field_name) == expected
    payload = obj.model_dump(by_alias=True, exclude_none=True)
    assert payload == ({api_name: expected} if expected is not None else {})
    assert json.loads(obj.model_dump_json(by_alias=True, exclude_none=True)) == payload


@pytest.mark.parametrize("api_name", PROFILES)
@pytest.mark.parametrize("invalid", [42, [42], [{}]])
def test_profile_references_reject_non_strings(api_name, invalid):
    with pytest.raises(ValidationError):
        Policy(**{api_name: invalid})


def test_get_and_update_policy_profiles(client, post):
    profiles = {name: ["example"] for name in PROFILES}
    payload = {"policyid": 42, "name": "branch", **profiles}
    post.return_value = {"status": {"code": 0}, "data": [payload]}
    obj = resolve(client.get(Policy(pkg="branch-policy", policyid=42))).first()
    assert obj.diameter_filter_profile == ["example"]
    assert obj.model_dump(by_alias=True, exclude_none=True) == payload
    post.return_value = {"status": {"code": 0}}
    assert resolve(obj.update()).success
    params = post.call_args.kwargs["request"]["params"][0]
    assert params == {"url": "/pm/config/adom/root/pkg/branch-policy/firewall/policy/42", "data": payload}


def test_profile_type_remains_an_enum():
    assert Policy(profile_type="single").profile_type == "single"
    with pytest.raises(ValidationError):
        Policy(profile_type=["single"])
