from agent.tools.suggest_patch import suggest_patch


def test_suggest_patch_small_change():
    original = "const x = '1'\nconsole.log(x)\n"
    modified = "const x = 1\nconsole.log(x)\n"
    diff = suggest_patch("assets/js/app.js", original, modified, context_lines=1, max_changed_lines=10)
    assert diff is not None
    assert "--- a/assets/js/app.js" in diff
    assert "+const x = 1" in diff or "-const x = '1'" in diff


def test_suggest_patch_cap_exceeded_returns_none():
    original = "\n".join([f"line {i}" for i in range(30)]) + "\n"
    modified = "\n".join([f"line {i} changed" for i in range(30)]) + "\n"
    diff = suggest_patch("big.txt", original, modified, max_changed_lines=10)
    assert diff is None

