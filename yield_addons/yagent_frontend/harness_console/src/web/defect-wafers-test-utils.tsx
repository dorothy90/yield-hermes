import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { vi } from 'vitest'
import { ConfirmHost } from '@/components/confirm-host'
import { DefectWafersPage } from './DefectWafers'
import type { DefectItem } from './defect-wafers-api'

export const registered = (month: number, day: number) => new Date(2026, month - 1, day, 12).toISOString()

/** An item as the server lists it. `wafers` come newest first: [seq, LOT, wafer]. */
export function defect(id: string, title: string, oper: string | null, wafers: [number, string, number][], at: string | null = null): DefectItem {
  return { id, title, oper, last_registered_at: at,
    wafers: wafers.map(([seq, lot_id, wf_id], i) => ({ seq, order: wafers.length - i, lot_id, wf_id, registered_at: at })) }
}

/** 25 dies, two of them failing. */
const map = { oper: 'STEP-A', lot_cd: 'X', end_tm: null, measurement_count: 1, min_row: 1, min_col: 1,
  grid: ['fpppp', 'ppfpp', 'ppppp', 'ppppp', 'ppppp'], die_count: 25, pass_count: 23, fail_count: 2,
  top_fail_bins: [{ name: 'EARLY', count: 1 }, { name: 'LATE', count: 1 }] }

interface Server { items: DefectItem[]; mapSource: 'ok' | 'unavailable'; listDown: boolean }

/** The page over a server that holds `items`; the returned `server` can change while the page is open. */
export function renderDefects(items: DefectItem[], state: Partial<Server> = {}) {
  const server: Server = { items, mapSource: 'ok', listDown: false, ...state }
  const fetcher = vi.fn<typeof fetch>(async (input, init) => {
    const url = new URL(String(input), 'http://localhost')
    const [id, part, seq] = url.pathname.split('/wafer-items')[1].split('/').slice(1)
    const item = server.items.find(entry => entry.id === id)
    if (!id) return server.listDown ? Response.json({ detail: 'down' }, { status: 503 }) : Response.json({ items: server.items })
    if (!item) return Response.json({ detail: 'Not found' }, { status: 404 })
    if (part === 'maps') {
      const ready = server.mapSource === 'ok', offset = Number(url.searchParams.get('offset'))
      const page = item.wafers.slice(offset, offset + Number(url.searchParams.get('limit')))
      return Response.json({ item_id: id, total: item.wafers.length, offset, source: { status: server.mapSource, detail: null },
        wafers: page.map(wafer => ({ ...wafer, status: ready ? 'ready' : 'unavailable', stale: false, map: ready ? map : null })) })
    }
    if (init?.method === 'PATCH') {
      const { title } = JSON.parse(String(init.body))
      if (server.items.some(entry => entry !== item && entry.title === title)) return Response.json({ detail: '같은 이름의 불량 항목이 이미 있습니다.' }, { status: 409 })
      server.items = server.items.map(entry => entry === item ? { ...item, title } : entry)
      return Response.json({ ...item, title })
    }
    const left = part === 'wafers' ? item.wafers.filter(wafer => wafer.seq !== Number(seq)) : []
    server.items = server.items.flatMap(entry => entry !== item ? entry : left.length ? { ...item, wafers: left } : [])
    return Response.json(part ? { item: left.length ? { ...item, wafers: left } : null } : { deleted: true })
  })
  const onAnalyze = vi.fn()
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  const view = render(<QueryClientProvider client={client}><ConfirmHost/>
    <DefectWafersPage fetcher={fetcher} container={{ current: null }} onAnalyze={onAnalyze}/></QueryClientProvider>)
  const deleted = () => fetcher.mock.calls.filter(([, init]) => init?.method === 'DELETE').map(([url]) => String(url))
  return { ...view, server, fetcher, onAnalyze, deleted }
}

export const cards = () => [...document.querySelectorAll('.defect-card strong')].map(title => title.textContent)
export const tile = (name: string) => screen.findByRole('region', { name })
