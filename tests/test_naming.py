from psd_tools_app.core.layer_model import BBox, LayerNode
from psd_tools_app.core.naming import apply_batch_rename, clean_name, normalize_tree_names


def make_node(layer_id: str, name: str) -> LayerNode:
    return LayerNode(
        layer_id=layer_id,
        original_name=name,
        kind="pixel",
        visible=True,
        bbox=BBox(0, 0, 10, 10),
    )


def test_clean_name_replaces_invalid_characters_and_collapses_underscores() -> None:
    assert clean_name(" 按钮-1.test  ") == "1_test"
    assert clean_name("btn-login") == "btn_login"


def test_clean_name_generates_fallback_for_empty_result() -> None:
    assert clean_name("中文", fallback_index=7) == "layer_007"
    assert clean_name("---", fallback_index=2) == "layer_002"


def test_normalize_tree_names_dedupes_globally() -> None:
    root = make_node("1", "btn-login")
    root.children.append(make_node("2", "btn_login"))

    reports = normalize_tree_names([root])

    assert root.name == "btn_login"
    assert root.children[0].name == "btn_login_1"
    assert [report.changed for report in reports] == [True, True]


def test_apply_batch_rename_supports_prefix_suffix_and_replace() -> None:
    node = make_node("1", "icon_user")

    apply_batch_rename([node], prefix="pre_", suffix="_hd", replace_from="user", replace_to="guest")

    assert node.name == "pre_icon_guest_hd"
