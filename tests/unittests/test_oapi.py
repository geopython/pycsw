from pathlib import Path
import pytest

from pycsw.ogc.api.oapi import gen_oapi
from pycsw.ogc.api.util import yaml_load

pytestmark = pytest.mark.unit

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "tests" / "functionaltests" / "suites" / "cite" / "default.yml"
OAPI_SCHEMA = (
    ROOT
    / "pycsw"
    / "core"
    / "schemas"
    / "ogc"
    / "ogcapi"
    / "records"
    / "part1"
    / "1.0"
    / "ogcapi-records-1.yaml"
)


def test_vendor_specific_parameters_default_is_empty_object():
    with CONFIG.open(encoding="utf-8") as fh:
        config = yaml_load(fh)

    oapi = gen_oapi(config, str(OAPI_SCHEMA))
    param = oapi["components"]["parameters"]["vendorSpecificParameters"]

    assert param["schema"]["type"] == "object"
    assert param["schema"]["additionalProperties"] is True
    assert param["schema"]["default"] == {}
