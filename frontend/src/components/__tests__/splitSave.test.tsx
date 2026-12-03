// @vitest-environment jsdom
import { act, StrictMode } from 'react'
import { createRoot, type Root } from 'react-dom/client'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import type { Note, TreeRow } from '../../api'

vi.mock('../RightPane', () => ({ default: () => null }))
vi.mock('../MarkdownEditor', () => ({ default: ({ content, onChange, readOnly }: { content: string; onChange?: (text: string) => void; readOnly?: boolean }) =>
  <textarea aria-label="Note body" value={content} readOnly={readOnly || !onChange} onChange={e => onChange?.(e.target.value)} /> }))
import App from '../../App'
import SplitEditor from '../SplitEditor'
import { readDraft, writeDraft } from '../../util/draft'

;(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true
const fixture: Note[] = ['Maple', 'Cedar', 'Birch'].map(name => ({
  id: name.toLowerCase(), user_id: 'split-test', title: `${name} report`, content: `${name} original.`,
  pinned: false, spine: '', beats: [], created_at: '2026-11-29T10:00:00Z', updated_at: '2026-11-29T10:00:00Z',
}))
let stored: Note[]
let root: Root | null = null
let host: HTMLDivElement
let failSave = false
let releaseSave: (() => void) | undefined
let releaseLatestSave: (() => void) | undefined
let holdLatestSave = false
let missingSave = false

beforeEach(() => {
  vi.useFakeTimers()
  stored = structuredClone(fixture)
  failSave = false; releaseSave = undefined; releaseLatestSave = undefined; holdLatestSave = false; missingSave = false
  window.history.replaceState({}, '', '/')
  localStorage.clear()
  localStorage.setItem('memoket-note-user', 'split-test')
  localStorage.setItem('memoket-note-split:split-test', JSON.stringify({ id: 'cedar', w: 420 }))
  vi.stubGlobal('ResizeObserver', class { observe() {} disconnect() {} })
  vi.stubGlobal('innerWidth', 1600)
  HTMLElement.prototype.scrollIntoView = vi.fn()
  vi.stubGlobal('fetch', async (input: string, init?: RequestInit) => {
    const path = String(input).split('?')[0]
    const id = path.match(/^\/api\/notes\/([^/]+)$/)?.[1]
    if (id && init?.method === 'PUT') {
      const edit = JSON.parse(String(init.body)) as { title: string; content: string }
      if (edit.content === 'Cedar first edit.') await new Promise<void>(resolve => { releaseSave = resolve })
      if (holdLatestSave && edit.content === 'Cedar latest edit.') await new Promise<void>(resolve => { releaseLatestSave = resolve })
      if (missingSave) return new Response(JSON.stringify({ detail: 'Fictional note no longer exists' }), { status: 404 })
      if (failSave) return new Response(JSON.stringify({ detail: 'Fictional storage unavailable' }), { status: 503 })
      stored = stored.map(note => note.id === id ? { ...note, ...edit, updated_at: new Date().toISOString() } : note)
      return Response.json(stored.find(note => note.id === id))
    }
    const rows: TreeRow[] = stored.map((note, position) => ({ id: `branch-${note.id}`, note_id: note.id,
      parent_note_id: 'root', position, is_expanded: false, title: note.title, preview: note.content,
      pinned: false, source: '', updated_at: note.updated_at, child_count: 0, cite_count: 0,
      ingested_at: '', fact_count: 0, branch_count: 1 }))
    return Response.json(path === '/api/notes' ? stored : id ? stored.find(note => note.id === id)
      : path === '/api/tree' ? rows : path === '/api/health' ? { llm: { ok: true }, asr: { ok: false } }
        : path.endsWith('/writing-feedback') ? null : [])
  })
})
afterEach(async () => {
  await act(async () => { releaseSave?.(); releaseLatestSave?.(); await Promise.resolve(); root?.unmount() })
  root = null; host?.remove(); vi.unstubAllGlobals(); vi.useRealTimers()
})
async function mount(strict = false) {
  host = document.createElement('div'); document.body.append(host); root = createRoot(host)
  await act(async () => { root!.render(strict ? <StrictMode><App /></StrictMode> : <App />) })
}
async function editSplit(content: string) {
  const input = host.querySelector<HTMLTextAreaElement>('.split-body textarea')!
  expect(input).not.toBeNull()
  await act(async () => {
    Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value')!.set!.call(input, content)
    input.dispatchEvent(new Event('input', { bubbles: true }))
  })
}
async function click(element: HTMLElement) { await act(async () => { element.click() }) }
async function startSlowSave() {
  await editSplit('Cedar first edit.')
  await act(async () => { await vi.advanceTimersByTimeAsync(800) })
  expect(releaseSave).toBeDefined()
  await editSplit('Cedar latest edit.')
}
async function replaceWithBirch() {
  const birch = Array.from(host.querySelectorAll<HTMLElement>('[role="treeitem"]')).find(row => row.textContent?.includes('Birch report'))!
  expect(birch).toBeDefined()
  await act(async () => { birch.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true })) })
  const openSplit = Array.from(document.querySelectorAll<HTMLElement>('[role="menuitem"]')).find(item => item.textContent?.startsWith('Open in split view'))!
  expect(openSplit).toBeDefined(); await click(openSplit)
}

it('keeps the split mounted until both the in-flight and latest edits are saved', async () => {
  await mount(); await startSlowSave()
  await click(host.querySelector('[title="Close split view"]')!)
  const stayedOpen = host.querySelector('.split-pane') !== null
  await act(async () => { releaseSave!() })
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar latest edit.')
  expect(stayedOpen).toBe(true)
  expect(host.querySelector('.split-pane')).toBeNull()
})

it('saves the latest split edit before replacing it with another note', async () => {
  await mount(); await startSlowSave()
  await replaceWithBirch()
  await act(async () => { releaseSave!() })
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar latest edit.')
  expect(host.querySelector<HTMLTextAreaElement>('.split-body textarea')?.value).toBe('Birch original.')
})

it('keeps a failed draft editable and allows closing after a successful retry', async () => {
  await mount(); await editSplit('Cedar unsaved edit.'); failSave = true
  await click(host.querySelector('[title="Close split view"]')!)
  expect(host.querySelector<HTMLTextAreaElement>('.split-body textarea')?.value).toBe('Cedar unsaved edit.')
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar original.')
  failSave = false
  await click(host.querySelector('[title="Close split view"]')!)
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar unsaved edit.')
  expect(host.querySelector('.split-pane')).toBeNull()
})

it('closes a clean split without changing the saved note', async () => {
  await mount(); await click(host.querySelector('[title="Close split view"]')!)
  expect(host.querySelector('.split-pane')).toBeNull()
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar original.')
})

it('honors a later close request while a replacement waits for saving', async () => {
  await mount(); await startSlowSave(); await replaceWithBirch()
  await click(host.querySelector('[title="Close split view"]')!)
  await act(async () => { releaseSave!() })
  expect(host.querySelector('.split-pane')).toBeNull()
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar latest edit.')
})

it('continues autosaving after StrictMode replays effect cleanup', async () => {
  await mount(true); await editSplit('Cedar strict-mode edit.')
  await act(async () => { await vi.advanceTimersByTimeAsync(800) })
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar strict-mode edit.')
})

it('retries the newest queued edit after an in-flight save fails during closing', async () => {
  await mount(); await startSlowSave(); failSave = true
  await click(host.querySelector('[title="Close split view"]')!)
  await act(async () => { releaseSave!() })
  expect(host.querySelector<HTMLTextAreaElement>('.split-body textarea')?.value).toBe('Cedar latest edit.')
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar original.')
  failSave = false
  await click(host.querySelector('[title="Close split view"]')!)
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar latest edit.')
  expect(host.querySelector('.split-pane')).toBeNull()
})


it('keeps a local split draft before the autosave delay elapses', async () => {
  await mount(); await editSplit('Cedar pending refresh.')
  expect(readDraft('cedar')).toMatchObject({ title: 'Cedar report', content: 'Cedar pending refresh.' })
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar original.')
})

it('recovers a split edit after failed saving and reopening the workspace', async () => {
  await mount(); failSave = true; await editSplit('Cedar recovered after refresh.')
  await act(async () => { await vi.advanceTimersByTimeAsync(800); root!.unmount() })
  host.remove(); root = null
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar original.')
  await mount()
  expect(host.querySelector<HTMLTextAreaElement>('.split-body textarea')?.value).toBe('Cedar recovered after refresh.')
  failSave = false
  await click(host.querySelector('[title="Close split view"]')!)
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar recovered after refresh.')
  expect(readDraft('cedar')).toBeNull()
})

it.each([['Cedar recovered title', 'Cedar recovered body.'], ['', 'Cedar recovered body.'], ['Cedar report', ''], ['Cedar renamed', 'Cedar original.']])('saves a recovered split draft with title %j and body %j', async (title, content) => {
  writeDraft('cedar', title, content)
  await mount(); await click(host.querySelector('[title="Close split view"]')!)
  expect(stored.find(note => note.id === 'cedar')).toMatchObject({ title, content })
  expect(readDraft('cedar')).toBeNull()
})

it('preserves the newer local split draft when an earlier save is acknowledged', async () => {
  holdLatestSave = true
  await mount(); await startSlowSave()
  await act(async () => { releaseSave!() })
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar first edit.')
  expect(readDraft('cedar')).toMatchObject({ title: 'Cedar report', content: 'Cedar latest edit.' })
  await act(async () => { releaseLatestSave!() })
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar latest edit.')
  expect(readDraft('cedar')).toBeNull()
})

it('discards an outdated split draft and keeps the saved body', async () => {
  localStorage.setItem('memoket-note-draft:cedar', JSON.stringify({ title: 'Old title', content: 'Old body.', at: 1 }))
  await mount()
  expect(host.querySelector<HTMLTextAreaElement>('.split-body textarea')?.value).toBe('Cedar original.')
  expect(readDraft('cedar')).toBeNull()
  await click(host.querySelector('[title="Close split view"]')!)
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar original.')
})

it('autosaves a restored split draft after StrictMode effect replay', async () => {
  writeDraft('cedar', 'Cedar report', 'Cedar strict recovery.')
  await mount(true)
  await act(async () => { await vi.advanceTimersByTimeAsync(800) })
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar strict recovery.')
  expect(readDraft('cedar')).toBeNull()
})

it('keeps probe edits out of local recovery storage and the saved library', async () => {
  writeDraft('cedar', 'Cedar real title', 'Cedar real unsaved body.')
  window.history.replaceState({}, '', '/?probe=fictional')
  host = document.createElement('div'); document.body.append(host); root = createRoot(host)
  await act(async () => { root!.render(<SplitEditor note={fixture[1]} onSaved={() => {}} />) })
  const input = host.querySelector<HTMLTextAreaElement>('textarea')!
  await act(async () => {
    Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value')!.set!.call(input, 'Cedar preview only.')
    input.dispatchEvent(new Event('input', { bubbles: true }))
    await vi.advanceTimersByTimeAsync(800)
  })
  expect(readDraft('cedar')).toMatchObject({ title: 'Cedar real title', content: 'Cedar real unsaved body.' })
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar original.')
})


it('recovers the newest queued edit after an older save advances the server revision', async () => {
  holdLatestSave = true
  await mount(); await startSlowSave()
  await act(async () => { await vi.advanceTimersByTimeAsync(1500); releaseSave!() })
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar first edit.')
  failSave = true
  await act(async () => { releaseLatestSave!(); root!.unmount() })
  host.remove(); root = null
  await mount()
  expect(host.querySelector<HTMLTextAreaElement>('.split-body textarea')?.value).toBe('Cedar latest edit.')
  failSave = false; holdLatestSave = false
  await click(host.querySelector('[title="Close split view"]')!)
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar latest edit.')
})

it('does not start an obsolete recovery write during StrictMode cleanup', async () => {
  writeDraft('cedar', 'Cedar report', 'Cedar first edit.')
  await mount(true); await editSplit('Cedar latest edit.')
  await act(async () => { await vi.advanceTimersByTimeAsync(800) })
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar latest edit.')
  await act(async () => { releaseSave?.() })
  expect(stored.find(note => note.id === 'cedar')?.content).toBe('Cedar latest edit.')
  expect(readDraft('cedar')).toBeNull()
})


it('makes a missing split note read-only while keeping its text available to copy', async () => {
  await mount(); missingSave = true; await editSplit('Cedar text to copy.')
  await act(async () => { await vi.advanceTimersByTimeAsync(800) })
  const input = host.querySelector<HTMLTextAreaElement>('.split-body textarea')!
  expect(input.value).toBe('Cedar text to copy.')
  expect(input.readOnly).toBe(true)
  expect(host.querySelector('.split-save-status')?.textContent).toMatch(/no longer exists/i)
  await click(host.querySelector('[title="Close split view"]')!)
  expect(host.querySelector('.split-pane')).toBeNull()
})

it('honors an explicit title change while a recovered split body is waiting to save', async () => {
  writeDraft('cedar', 'Cedar recovered title', 'Cedar recovered body.')
  host = document.createElement('div'); document.body.append(host); root = createRoot(host)
  const render = async (note: Note) => { await act(async () => {
    root!.render(<div className="split-body"><SplitEditor note={note} onSaved={() => {}} /></div>)
  }) }
  await render(fixture[1]); failSave = true
  await act(async () => { await vi.advanceTimersByTimeAsync(800) })
  const renamed = { ...fixture[1], title: 'Cedar explicit rename', updated_at: new Date().toISOString() }
  stored = stored.map(note => note.id === 'cedar' ? renamed : note)
  await render(renamed)
  expect(readDraft('cedar')).toMatchObject({ title: 'Cedar explicit rename', content: 'Cedar recovered body.' })
  failSave = false; await editSplit('Cedar edited after rename.')
  await act(async () => { await vi.advanceTimersByTimeAsync(800) })
  expect(stored.find(note => note.id === 'cedar')).toMatchObject({ title: 'Cedar explicit rename', content: 'Cedar edited after rename.' })
})
