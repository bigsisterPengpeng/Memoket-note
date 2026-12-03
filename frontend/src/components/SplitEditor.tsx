/** Autosaved secondary editor. Mount with key={note.id}. */
import { useEffect, useMemo, useRef, useState, type MutableRefObject } from 'react'
import * as api from '../api'
import type { Note } from '../api'
import MarkdownEditor from './MarkdownEditor'
import { createAutosave } from '../util/autosave'
import { clearDraft, readDraft, resolveDraft, writeDraft } from '../util/draft'
import { friendlyError } from '../util/friendlyError'
import { toast } from '../toast'
import { t } from '../i18n'

const SAVE_DELAY_MS = 800

export default function SplitEditor({ note, onSaved, flushRef }: {
  note: Note
  onSaved: (n: Note) => void
  /** Flush before closing, replacing or moving this note to the main pane. */
  flushRef?: MutableRefObject<(() => Promise<void>) | null>
}) {
  const probing = useMemo(() => !!new URLSearchParams(location.search).get('probe'), [])
  const [recovery] = useState(() => resolveDraft(note, probing ? null : readDraft(note.id), false))
  const [content, setContent] = useState(recovery.content)
  const recoveredTitle = useRef<string | null>(recovery.restored ? recovery.title : null)
  const announced = useRef(false)
  const incomingTitle = useRef(note.title)
  const missing = useRef(false)
  const [status, setStatus] = useState<'' | 'saving' | 'saved' | 'error' | 'missing'>('')
  const live = useRef({ note, onSaved })
  live.current = { note, onSaved }

  useEffect(() => {
    if (note.title !== incomingTitle.current) {
      recoveredTitle.current = null
      incomingTitle.current = note.title
      const draft = probing ? null : readDraft(note.id)
      if (draft) writeDraft(note.id, note.title, draft.content,
        Math.max(draft.at, Date.parse(note.updated_at) + 1))
    } else if (note.title === recoveredTitle.current) recoveredTitle.current = null
  }, [note.id, note.title, note.updated_at, probing])

  const saverRef = useRef<ReturnType<typeof createAutosave> | null>(null)
  useEffect(() => {
    let active = true
    const saver = createAutosave({
      delay: SAVE_DELAY_MS,
      save: async (next) => {
        if (probing) { if (active) setStatus('saved'); return }
        if (active) setStatus('saving')
        const { note, onSaved } = live.current
        const title = recoveredTitle.current ?? note.title
        const saved = await api.saveNote(note.id, title, next)
        const draft = readDraft(note.id)
        if (draft?.title === title && draft.content === next) clearDraft(note.id)
        else if (draft && draft.at <= Date.parse(saved.updated_at)) {
          // This revision predates edits queued behind the acknowledged request.
          writeDraft(note.id, draft.title, draft.content, Date.parse(saved.updated_at) + 1)
        }
        onSaved(saved)
        if (active) setStatus('saved')
      },
      onError: (error) => {
        if (/^404\b/.test(error instanceof Error ? error.message : String(error))) {
          saver.dispose()
          missing.current = true
          if (active) setStatus('missing')
          return
        }
        if (active) setStatus('error')
        toast(t('The split-view note was not saved: {err}', { err: friendlyError(error) }), 'error')
      },
    })
    saverRef.current = saver
    if (recovery.clear) clearDraft(live.current.note.id)
    if (recovery.restored) {
      saver.change(recovery.content)
      if (!announced.current) {
        announced.current = true
        toast(t('Unsaved content from last time has been restored and will be saved on the next autosave'))
      }
    }
    const flush = () => saver.flush()
    if (flushRef) flushRef.current = flush
    return () => {
      active = false
      if (saverRef.current === saver) saverRef.current = null
      if (flushRef?.current === flush) flushRef.current = null
      saver.dispose()
    }
  }, [probing, flushRef, recovery])

  useEffect(() => {
    if (!saverRef.current?.dirty()) setContent(note.content)
  }, [note.content])

  const onChange = (next: string) => {
    if (missing.current) return
    setContent(next)
    if (!probing) writeDraft(note.id, recoveredTitle.current ?? note.title, next)
    saverRef.current?.change(next)
  }

  return (
    <>
      <MarkdownEditor content={content} onChange={onChange} readOnly={status === 'missing'} placeholder={t('Write here…')} />
      {status && (
        <div className="split-save-status muted" aria-live="polite">
          {status === 'missing' ? t('This note no longer exists. Copy your text before closing the split view.') : status === 'saving' ? t('Saving…') : status === 'saved' ? t('Saved') : t('Not saved; your changes stay here and the next edit retries')}
        </div>
      )}
    </>
  )
}
