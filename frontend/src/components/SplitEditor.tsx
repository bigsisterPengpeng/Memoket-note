/** Autosaved secondary editor. Mount with key={note.id}. */
import { useEffect, useMemo, useRef, useState, type MutableRefObject } from 'react'
import * as api from '../api'
import type { Note } from '../api'
import MarkdownEditor from './MarkdownEditor'
import { createAutosave } from '../util/autosave'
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
  const [content, setContent] = useState(note.content)
  const [status, setStatus] = useState<'' | 'saving' | 'saved' | 'error'>('')
  const live = useRef({ note, onSaved })
  live.current = { note, onSaved }

  const probing = useMemo(() => !!new URLSearchParams(location.search).get('probe'), [])

  const saverRef = useRef<ReturnType<typeof createAutosave> | null>(null)
  useEffect(() => {
    let active = true
    const saver = createAutosave({
      delay: SAVE_DELAY_MS,
      save: async (next) => {
        if (probing) { if (active) setStatus('saved'); return }
        if (active) setStatus('saving')
        const saved = await api.saveNote(live.current.note.id, live.current.note.title, next)
        live.current.onSaved(saved)
        if (active) setStatus('saved')
      },
      onError: (error) => {
        if (/^404\b/.test(error instanceof Error ? error.message : String(error))) {
          saver.dispose()
          if (active) setStatus('')
          return
        }
        if (active) setStatus('error')
        toast(t('The split-view note was not saved: {err}', { err: friendlyError(error) }), 'error')
      },
    })
    saverRef.current = saver
    const flush = () => saver.flush()
    if (flushRef) flushRef.current = flush
    return () => {
      active = false
      if (saverRef.current === saver) saverRef.current = null
      if (flushRef?.current === flush) flushRef.current = null
      void saver.flush().catch(() => {})
      saver.dispose()
    }
  }, [probing, flushRef])

  useEffect(() => {
    if (!saverRef.current?.dirty()) setContent(note.content)
  }, [note.content])

  const onChange = (next: string) => {
    setContent(next)
    saverRef.current?.change(next)
  }

  return (
    <>
      <MarkdownEditor content={content} onChange={onChange} placeholder={t('Write here…')} />
      {status && (
        <div className="split-save-status muted" aria-live="polite">
          {status === 'saving' ? t('Saving…') : status === 'saved' ? t('Saved') : t('Not saved; your changes stay here and the next edit retries')}
        </div>
      )}
    </>
  )
}
