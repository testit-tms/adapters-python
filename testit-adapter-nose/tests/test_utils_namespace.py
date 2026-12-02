import types

from testit_adapter_nose import utils


def _make_test_function(module_name: str, qualname: str = "test_annotations"):
    def test_annotations():
        pass

    test_annotations.__module__ = module_name
    test_annotations.__qualname__ = qualname
    return test_annotations


def test_namespace_uses_module_name():
    item = types.SimpleNamespace(id=lambda: "tests.test_annotations.test_annotations")
    function = _make_test_function("tests.test_annotations")

    assert utils.__get_namespace_from(item, function) == "tests.test_annotations"


def test_fullname_uses_module_and_qualname():
    function = _make_test_function("tests.test_annotations")

    assert utils.__get_fullname(function) == (
        "tests.test_annotations.test_annotations"
    )


def test_namespace_attribute_override():
    item = types.SimpleNamespace(id=lambda: "ignored")
    function = _make_test_function("tests.test_annotations")
    function.test_namespace = "custom.namespace"

    assert utils.__get_namespace_from(item, function) == "custom.namespace"
