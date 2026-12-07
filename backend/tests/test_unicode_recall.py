"""Recall complete Unicode words without confusing their ASCII fragments."""
from __future__ import annotations

import xml.etree.ElementTree as ET

from fastapi.testclient import TestClient
import pytest

from app.database.kite.kite_memory import UserMemory
from app.database.kb import search
from app.harness.tools import ToolContext, memory_tools
from app.main import app


@pytest.fixture()
def memory():
    memory = UserMemory('fictional-unicode-regression')
    root = ET.fromstring(memory.ensure().read_text())
    timeline = root.find('timeline')
    for unit, text in [
        ('note-greek', 'Η δοκιμή του φανταστικού σταθμού τελείωσε.'),
        ('note-russian', 'Поставка для вымышленной мастерской назначена на среду.'),
        ('note-french', 'La réunion du projet fictif Maple est prévue vendredi.'),
        ('note-english', 'The fictional workers union approved a workshop.'),
        ('note-tea', 'Le thé du jardin fictif est prêt.'),
        ('note-english-tea', 'The fictional garden tea is ready.'),
        ('md-greek', 'Η δοκιμή του φανταστικού εισαγόμενου αρχείου τελείωσε.'),
    ]:
        session = ET.SubElement(timeline, 'session', id=unit, date='2026-12-01', title='Fictional Unicode fixture', dur='1m')
        ET.SubElement(session, 'line', id=unit + '-L1', who='user').text = text
        ET.SubElement(session, 'fact', id=unit + '-F1', t='2026-12-01', kind='decision', conf='high', topics='work', src=unit + '-L1').text = text
    ET.ElementTree(root).write(memory.path, encoding='utf-8', xml_declaration=True)
    memory.invalidate()
    return memory


@pytest.mark.parametrize('evidence', [False, True])
@pytest.mark.parametrize('query, expected', [
    ('ΔΟΚΙΜΉ', ['note-greek-F1']),
    ('ПОСТАВКА', ['note-russian-F1']),
    ('réunion', ['note-french-F1']),
    ('union', ['note-english-F1']),
])
def test_complete_words_recall_only_their_matching_facts(memory, query, expected, evidence):
    rows, _, _ = memory.recall(query, scope='notes', evidence=evidence)
    assert [row['id'] for row in rows] == expected


def test_unicode_query_keeps_source_filter_and_citable_lines(memory):
    rows, _, _ = memory.recall('δοκιμή', scope='imports', evidence=True)
    assert [row['id'] for row in rows] == ['md-greek-F1']
    assert memory.fact_sources('md-greek-F1')[0]['text'] == 'Η δοκιμή του φανταστικού εισαγόμενου αρχείου τελείωσε.'
    assert not memory.recall('поставка', scope='imports', evidence=True)[0]


@pytest.mark.parametrize('term, text, expected', [
    ('équipe', 'Une équipe fictive.', ['équipe']),
    ('équipe', 'Un équipement fictif.', []),
    ('union', 'Une réunion fictive.', []),
    ('maple', 'Maple_2026', ['maple']),
    ('maple', '\u67ab\u53f6Maple\u9879\u76ee', ['maple']),
])
def test_word_boundaries_respect_unicode_letters_and_existing_separators(term, text, expected):
    assert search._hits([term], text) == expected


def test_writing_search_tool_retrieves_unicode_facts(memory):
    result = memory_tools.search_memory(ToolContext(user=memory.user_id, scope='notes'), query='δοκιμή')
    assert 'note-greek-F1' in result and 'md-greek-F1' not in result


def test_recall_endpoint_returns_unicode_source_evidence(memory):
    response = TestClient(app).post('/api/memory/recall', json={'query': 'поставка', 'scope': 'notes'}, headers={'X-User-Id': memory.user_id})
    assert response.status_code == 200
    assert [row['id'] for row in response.json()['facts']] == ['note-russian-F1']


@pytest.mark.parametrize('query, expected', [('thé ?', ['note-tea-F1']), ('tea ?', ['note-english-tea-F1'])])
def test_short_unicode_words_have_the_same_evidence_threshold_as_english(memory, query, expected):
    rows, _, _ = memory.recall(query, scope='notes', evidence=True)
    assert [row['id'] for row in rows] == expected


def test_displayed_evidence_keeps_matched_words_without_unmatched_query_text(memory):
    response = TestClient(app).post('/api/memory/recall', json={'query': 'Quand réunion ?', 'scope': 'notes'}, headers={'X-User-Id': memory.user_id})
    assert response.status_code == 200
    assert [row['id'] for row in response.json()['facts']] == ['note-french-F1']
    assert response.json()['terms'] == ['réunion']


@pytest.mark.parametrize('query', ['réunion', 're\u0301union'])
@pytest.mark.parametrize('evidence', [False, True])
def test_canonical_accents_recall_both_forms_without_rewriting_sources(memory, query, evidence):
    root = ET.parse(memory.path)
    session = ET.SubElement(root.getroot().find('timeline'), 'session', id='note-decomposed', date='2026-12-01', title='Fictional decomposed fixture', dur='1m')
    original = 'La re\u0301union du projet fictif Maple est prévue vendredi.'
    ET.SubElement(session, 'line', id='note-decomposed-L1', who='user').text = original
    ET.SubElement(session, 'fact', id='note-decomposed-F1', t='2026-12-01', kind='decision', conf='high', topics='work', src='note-decomposed-L1').text = original
    root.write(memory.path, encoding='utf-8', xml_declaration=True)
    memory.invalidate()
    before = memory.path.read_bytes()
    rows, _, _ = memory.recall(query, scope='notes', evidence=evidence)
    assert {row['id'] for row in rows} == {'note-french-F1', 'note-decomposed-F1'}
    assert memory.fact_sources('note-decomposed-F1')[0]['text'] == original
    assert memory.path.read_bytes() == before
    assert [row['id'] for row in memory.recall('union', scope='notes', evidence=evidence)[0]] == ['note-english-F1']
