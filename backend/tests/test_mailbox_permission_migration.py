from pathlib import Path
import ast


def test_mailbox_permission_migration_seeds_vocabulary_only():
    migration_path = (
        Path(__file__).parents[1]
        / "migrations"
        / "versions"
        / "0023_mailbox_permission_vocabulary.py"
    )
    source = migration_path.read_text(encoding="utf-8")
    tree = ast.parse(source)

    permission_codes = {
        node.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant)
        and isinstance(node.value, str)
        and node.value.startswith("mailboxes:")
    }
    assert permission_codes == {
        "mailboxes:read",
        "mailboxes:connect",
        "mailboxes:sync",
    }

    # Permission vocabulary must not silently grant access to a tenant role.
    assert "role_permissions" not in source
    assert "granted_by_subject" not in source
    assert "authority_ref" not in source


def test_mailbox_permissions_are_marked_restricted():
    migration_path = (
        Path(__file__).parents[1]
        / "migrations"
        / "versions"
        / "0023_mailbox_permission_vocabulary.py"
    )
    tree = ast.parse(migration_path.read_text(encoding="utf-8"))
    restricted_entries = [
        node for node in ast.walk(tree)
        if isinstance(node, ast.Dict)
        and any(
            isinstance(key, ast.Constant) and key.value == "sensitivity"
            for key in node.keys
        )
    ]
    assert len(restricted_entries) == 3
    for entry in restricted_entries:
        pairs = {
            key.value: value.value
            for key, value in zip(entry.keys, entry.values)
            if isinstance(key, ast.Constant)
            and isinstance(value, ast.Constant)
        }
        assert pairs["sensitivity"] == "restricted"
