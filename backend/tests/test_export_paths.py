"""Fictional libraries export without path collisions or merged parent folders."""
import io
import re
import unicodedata
import zipfile
from urllib.parse import unquote, urlsplit

from fastapi.testclient import TestClient
import pytest

from app.database import assets, exporters, store
from app.main import app
from app.routers.export import build_export

USER = 'fictional-export-paths'


def note(title, content='', parent=store.ROOT_ID):
    return store.create_note(USER, title, content or f'Fictional {title} body.', parent_id=parent)


def rendered():
    return {file.note_id: file for file in exporters.render_tree(USER) if file.note_id}


def test_same_named_parents_keep_separate_subtrees():
    first = note('Maple')
    first_child = note('Milestones', parent=first['id'])
    second = note('Maple')
    second_child = note('Milestones', parent=second['id'])
    files = rendered()
    assert files[first['id']].path == 'Maple/Maple.md'
    assert files[first_child['id']].path == 'Maple/Milestones.md'
    assert files[second['id']].path == 'Maple (2)/Maple.md'
    assert files[second_child['id']].path == 'Maple (2)/Milestones.md'


@pytest.mark.parametrize('branch_first', [False, True])
def test_file_directory_collisions_produce_a_fully_extractable_zip(tmp_path, branch_first):
    if branch_first:
        parent = note('Maple.md')
        note('Maple')
    else:
        note('Maple')
        parent = note('Maple.md')
    note('Outline', parent=parent['id'])
    response = TestClient(app).get('/api/export/markdown', headers={'X-User-Id': USER})
    assert response.status_code == 200
    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        archive.extractall(tmp_path)
    markdown = [path for path in tmp_path.rglob('*.md') if path.is_file()]
    assert len(markdown) == 3
    assert {re.search(r'^id: (.+)$', f.read_text(), re.M)[1] for f in markdown} == {n['id'] for n in store.list_notes(USER)}


@pytest.mark.parametrize('first_title, second_title, second_path', [
    ('Report', 'report', 'report (2).md'),
    ('Café', 'Cafe\u0301', 'Cafe\u0301 (2).md'),
    ('Maple/Plan', 'Maple:Plan', 'Maple Plan (2).md'),
])
def test_case_canonical_and_sanitized_filename_collisions(first_title, second_title, second_path):
    first = note(first_title)
    second = note(second_title)
    files = rendered()
    assert files[second['id']].path == second_path
    keys = [unicodedata.normalize('NFC', f.path).casefold() for f in files.values()]
    assert len(set(keys)) == len(keys) == 2
    assert first['id'] in files[first['id']].content and second['id'] in files[second['id']].content


def test_preexisting_numbered_name_is_not_reused():
    note('Report (2)')
    note('Report')
    last = note('report')
    assert rendered()[last['id']].path == 'report (3).md'


def test_colliding_folder_rename_keeps_internal_links_and_clone_targets(tmp_path):
    first = note('Maple')
    note('First child', parent=first['id'])
    second = note('Maple')
    child = note('Milestones', parent=second['id'])
    store.update_note(USER, first['id'], first['title'], f"See [milestones](note://{child['id']}).")
    store.attach(USER, child['id'])
    with zipfile.ZipFile(io.BytesIO(build_export(USER))) as archive:
        archive.extractall(tmp_path)
    text = (tmp_path/'Maple/Maple.md').read_text()
    relative = re.search(r'\]\(<([^>]+)>\)', text)[1]
    target = (tmp_path/'Maple'/unquote(urlsplit(relative).path)).resolve()
    assert target == (tmp_path/'Maple (2)/Milestones.md').resolve()
    assert child['id'] in target.read_text()
    assert 'Maple (2)/Milestones.md' in (tmp_path/'Milestones.link.txt').read_text()


def test_export_metadata_and_asset_directories_are_reserved(tmp_path, monkeypatch):
    source = tmp_path/'source'
    source.mkdir()
    filename = 'a'*24+'.png'
    (source/filename).write_bytes(b'fictional-asset')
    monkeypatch.setattr(assets, 'assets_dir', lambda: source)
    parent = note('_ASSETS', f'![Fixture](/api/assets/{filename})')
    note('Child', parent=parent['id'])
    readme = note('README.txt')
    note('Child', parent=readme['id'])
    out = tmp_path/'export'
    with zipfile.ZipFile(io.BytesIO(build_export(USER))) as archive:
        archive.extractall(out)
    assert (out/'README.txt').is_file()
    assert (out/'README.txt (2)/README.txt.md').is_file()
    assert (out/'_ASSETS (2)/_ASSETS.md').is_file()
    assert (out/'_assets'/filename).read_bytes() == b'fictional-asset'


def test_unfiled_namespace_stays_separate_from_a_user_folder():
    parent = note('_Unfiled')
    note('Child', parent=parent['id'])
    orphan = note('Loose draft')
    with store.connect() as db:
        db.execute('DELETE FROM branches WHERE user_id=? AND note_id=?', (USER, orphan['id']))
        db.commit()
    files = rendered()
    assert files[parent['id']].path == '_Unfiled (2)/_Unfiled.md'
    assert files[orphan['id']].path == '_Unfiled/Loose draft.md'


def test_unambiguous_names_and_selected_export_links_remain_stable():
    parent = note('Cedar')
    child = note('Outline', parent=parent['id'])
    store.update_note(USER, parent['id'], parent['title'], f"See [outline](note://{child['id']}).")
    files = exporters.render_tree(USER, only={parent['id']})
    assert len(files) == 1 and files[0].path == 'Cedar/Cedar.md'
    assert 'outline (note not included in this export)' in files[0].content


def test_vault_export_writes_each_colliding_note_and_preserves_external_edits(tmp_path):
    first = note('Maple')
    note('Milestones', parent=first['id'])
    second = note('Maple')
    child = note('Milestones', parent=second['id'])
    note('Report')
    branch = note('Report.md')
    note('Outline', parent=branch['id'])
    client = TestClient(app)

    def export():
        response = client.post('/api/export/obsidian', json={'vault_dir': str(tmp_path)},
                               headers={'X-User-Id': USER})
        assert response.status_code == 200, response.text
        return response.json()

    result = export()
    assert result['written'] == 7 and not result['failed'] and not result['conflicts']
    assert (tmp_path/'Maple/Milestones.md').is_file()
    target = tmp_path/'Maple (2)/Milestones.md'
    assert child['id'] in target.read_text()
    assert (tmp_path/'Report.md').is_file()
    assert (tmp_path/'Report.md (2)/Report.md.md').is_file()
    receipt = store.get_remote(USER, child['id'], 'obsidian')
    assert receipt['remote_path'] == 'Maple (2)/Milestones.md'
    assert receipt['remote_rev'] == str(tmp_path.resolve())
    assert export()['skipped'] == 7
    target.write_text('Edited in a fictional vault.')
    result = export()
    assert result['skipped'] == 6 and result['conflicts'] == ['Maple (2)/Milestones.md']
    assert target.read_text() == 'Edited in a fictional vault.'
