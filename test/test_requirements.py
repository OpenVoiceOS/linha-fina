from importlib.metadata import requires

import pytest
from packaging.requirements import Requirement


@pytest.mark.xfail(strict=True, reason="linha-fina#39")
def test_accepts_ovos_plugin_manager_3():
    deps = [Requirement(r) for r in requires("linha-fina")]
    opm = next(d for d in deps if d.name == "ovos-plugin-manager")
    assert opm.specifier.contains("3.3.0a1", prereleases=True)
