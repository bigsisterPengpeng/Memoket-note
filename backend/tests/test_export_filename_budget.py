"""Fictional exports fit a 255-byte UTF-8 component contract."""

import io
from pathlib import PurePosixPath
import re
from urllib.parse import unquote, urlsplit
import zipfile

from fastapi.testclient import TestClient
import pytest

from app.database import assets, exporters, store
from app.main import app

USER = "fictional-export-budget"


def assert_components_fit(paths):
    for path in paths:
        for component in PurePosixPath(path).parts:
            assert len(component.encode("utf-8")) <= 255, path


@pytest.mark.parametrize("title", ["🍁"*80, "🚀"*80, "\U00010400"*80])
def test_multibyte_title_exports_within_the_component_budget(title):
    note = store.create_note(USER, title, "Fictional long-title evidence.")
    files = exporters.render_tree(USER)
    assert len(files) == 1
    assert_components_fit([files[0].path])
    assert files[0].path.endswith(".md")
    assert f"title: {title}" in files[0].content
    assert store.get_note(USER, note["id"])["title"] == title


@pytest.mark.parametrize("title, path", [
    ("a"*100, "a"*80+".md"),
    ("🍁"*60, "🍁"*60+".md"),
    ("Café", "Café.md"),
    ("a"*79+".tail", "a"*79+"..md"),
])
def test_existing_within_budget_names_are_unchanged(title, path):
    store.create_note(USER, title, "Fictional unchanged name.")
    assert exporters.render_tree(USER)[0].path == path


def test_numbered_collisions_reserve_space_for_double_digit_suffixes():
    notes = [store.create_note(USER, "🍁"*80, f"Fictional draft {i}.") for i in range(12)]
    files = exporters.render_tree(USER)
    assert_components_fit(file.path for file in files)
    assert len({file.path for file in files}) == 12
    assert {file.note_id for file in files} == {note["id"] for note in notes}
    assert any(file.path.endswith(" (10).md") for file in files)
    assert all(file.path.endswith(".md") for file in files)


def test_distinct_titles_clipped_to_one_stem_still_have_distinct_paths():
    first = store.create_note(USER, "🍁"*63+"A", "First fictional version.")
    second = store.create_note(USER, "🍁"*63+"B", "Second fictional version.")
    files = {file.note_id: file for file in exporters.render_tree(USER)}
    assert_components_fit(file.path for file in files.values())
    assert files[first["id"]].path == "🍁"*63+".md"
    assert files[second["id"]].path == "🍁"*62+" (2).md"
    assert first["title"] in files[first["id"]].content
    assert second["title"] in files[second["id"]].content


def test_zip_vault_links_clone_extensions_and_assets_survive_shortened_names(tmp_path, monkeypatch):
    source_assets = tmp_path/"source-assets"
    source_assets.mkdir()
    asset_name = "a"*24+".png"
    (source_assets/asset_name).write_bytes(b"fictional-image")
    monkeypatch.setattr(assets, "assets_dir", lambda: source_assets)
    first = store.create_note(USER, "🍁"*80, "Fictional first folder.")
    first_child = store.create_note(USER, "🚀"*80, "First fictional evidence.", parent_id=first["id"])
    second = store.create_note(USER, "🍁"*80, "Fictional second folder.")
    second_child = store.create_note(USER, "🚀"*80, "Second fictional evidence.", parent_id=second["id"])
    content = f"[Second](note://{second_child['id']})\n![Fixture](/api/assets/{asset_name})"
    store.update_note(USER, first["id"], first["title"], content)
    store.attach(USER, first_child["id"])
    store.attach(USER, second_child["id"])
    client = TestClient(app)
    headers = {"X-User-Id": USER}
    response = client.get("/api/export/markdown", headers=headers)
    assert response.status_code == 200
    out = tmp_path/"zip"
    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        names = archive.namelist()
        assert_components_fit(names)
        archive.extractall(out)
    notes = {}
    for path in out.rglob("*.md"):
        body = path.read_text()
        notes[re.search(r"^id: (.+)$", body, re.M)[1]] = path
    assert set(notes) == {first["id"], first_child["id"], second["id"], second_child["id"]}
    body = notes[first["id"]].read_text()
    href = re.search(r"\[Second\]\(<([^>]+)>\)", body)[1]
    assert (notes[first["id"]].parent/unquote(urlsplit(href).path)).resolve() == notes[second_child["id"]].resolve()
    clones = list(out.glob("*.link.txt"))
    assert len(clones) == 2
    assert any(str(notes[first_child["id"]].relative_to(out)) in clone.read_text() for clone in clones)
    assert any(str(notes[second_child["id"]].relative_to(out)) in clone.read_text() for clone in clones)
    assert (out/"_assets"/asset_name).read_bytes() == b"fictional-image"
    vault = tmp_path/"vault"
    vault.mkdir()
    response = client.post("/api/export/obsidian", headers=headers, json={"vault_dir": str(vault)})
    assert response.status_code == 200
    result = response.json()
    assert result["written"] == 6 and not result["failed"], result
    assert all((vault/path).read_bytes() == (out/path).read_bytes() for path in names if path != "README.txt")
    assert store.get_note(USER, first["id"])["content"] == content


def test_duplicate_short_clone_markers_keep_the_complete_link_extension():
    first = store.create_note(USER, "Maple", "Fictional first folder.")
    first_child = store.create_note(USER, "Rocket", "First fictional evidence.", parent_id=first["id"])
    second = store.create_note(USER, "Cedar", "Fictional second folder.")
    second_child = store.create_note(USER, "Rocket", "Second fictional evidence.", parent_id=second["id"])
    store.attach(USER, first_child["id"])
    store.attach(USER, second_child["id"])
    markers = [file for file in exporters.render_tree(USER) if not file.note_id]
    assert {file.path for file in markers} == {"Rocket.link.txt", "Rocket (2).link.txt"}
    assert any("Maple/Rocket.md" in file.content for file in markers)
    assert any("Cedar/Rocket.md" in file.content for file in markers)
