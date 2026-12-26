"""Exported note links resolve to their actual fictional filenames as URLs."""

import io
import re
from urllib.parse import unquote, urlsplit
import zipfile

from fastapi.testclient import TestClient
import pytest

from app.database import exporters, store
from app.main import app

USER = "fictional-export-links"


@pytest.mark.parametrize("title, destination", [
    ("Maple #1", "Maple%20%231.md"),
    ("Budget 100%", "Budget%20100%25.md"),
    ("Literal %2F", "Literal%20%252F.md"),
    ("Café [rev 2]", "Caf%C3%A9%20%5Brev%202%5D.md"),
    ("Plan (final)", "Plan%20%28final%29.md"),
    ("Maple&cedar", "Maple%26cedar.md"),
    ("Simple", "Simple.md"),
    ("release-1.2", "release-1.2.md"),
])
def test_exported_link_is_a_url_for_the_original_filename(tmp_path, title, destination):
    target = store.create_note(USER, title, "Fictional target evidence.")
    source = store.create_note(USER, "Draft", f"See [evidence](note://{target['id']}).")
    files = {file.note_id: file for file in exporters.render_tree(USER)}
    assert f"[evidence](<{destination}>)" in files[source["id"]].content
    parsed = urlsplit(destination)
    assert not parsed.fragment and not parsed.query
    (tmp_path/files[target["id"]].path).write_text(files[target["id"]].content)
    assert target["id"] in (tmp_path/unquote(parsed.path)).read_text()
    assert files[target["id"]].path == title+".md"
    assert store.get_note(USER, source["id"])["content"] == source["content"]


def test_zip_and_vault_links_resolve_after_nested_and_numbered_path_allocation(tmp_path):
    store.create_note(USER, "Plan #1", "First fictional plan.")
    target = store.create_note(USER, "Plan #1", "Second fictional plan.")
    parent = store.create_note(USER, "Maple #1", "Fictional folder.")
    source = store.create_note(USER, "Draft 100%", (
        f"See [second plan](note://{target['id']}).\n"
        "[External](https://example.test/plan#section)\n"
        "[Local](../original%20file.md#section)\n"
        "[Missing](note://ffffffffffff)\n"
    ), parent_id=parent["id"])
    client = TestClient(app)
    response = client.get("/api/export/markdown", headers={"X-User-Id": USER})
    assert response.status_code == 200
    out = tmp_path/"zip"
    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        archive.extractall(out)
    source_path = out/"Maple #1/Draft 100%.md"
    body = source_path.read_text()
    destination = re.search(r"\[second plan\]\(<([^>]+)>\)", body)[1]
    assert destination == "../Plan%20%231%20%282%29.md"
    parsed = urlsplit(destination)
    assert not parsed.fragment and not parsed.query
    assert target["id"] in (source_path.parent/unquote(parsed.path)).read_text()
    assert "[External](https://example.test/plan#section)" in body
    assert "[Local](../original%20file.md#section)" in body
    assert "[Missing](note://ffffffffffff)" in body
    vault = tmp_path/"vault"
    vault.mkdir()
    response = client.post("/api/export/obsidian", headers={"X-User-Id": USER}, json={"vault_dir": str(vault)})
    assert response.status_code == 200
    assert response.json()["written"] == 4 and not response.json()["failed"]
    assert (vault/"Maple #1/Draft 100%.md").read_text() == body
    assert target["id"] in (vault/"Maple #1"/unquote(parsed.path)).read_text()
    assert store.get_note(USER, source["id"])["content"] == source["content"]


def test_selected_export_does_not_restore_a_link_to_an_omitted_note():
    target = store.create_note(USER, "Maple #1", "Fictional target.")
    source = store.create_note(USER, "Draft", f"See [evidence](note://{target['id']}).")
    files = exporters.render_tree(USER, only={source["id"]})
    assert len(files) == 1
    assert "evidence (note not included in this export)" in files[0].content
    assert "note://" not in files[0].content


def test_nested_directory_names_are_encoded_without_losing_relative_separators(tmp_path):
    source_parent = store.create_note(USER, "Maple #1", "Fictional source folder.")
    nested = store.create_note(USER, "Reviews", "Fictional nested folder.", parent_id=source_parent["id"])
    target_parent = store.create_note(USER, "Cedar #2", "Fictional target folder.")
    target = store.create_note(USER, "Budget 100%", "Fictional budget.", parent_id=target_parent["id"])
    source = store.create_note(USER, "Draft", f"[budget](note://{target['id']})", parent_id=nested["id"])
    files = {file.note_id: file for file in exporters.render_tree(USER)}
    body = files[source["id"]].content
    assert "[budget](<../../Cedar%20%232/Budget%20100%25.md>)" in body
    for file in files.values():
        path = tmp_path/file.path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(file.content)
    destination = re.search(r"\[budget\]\(<([^>]+)>\)", body)[1]
    resolved = (tmp_path/files[source["id"]].path).parent/unquote(urlsplit(destination).path)
    assert target["id"] in resolved.read_text()
