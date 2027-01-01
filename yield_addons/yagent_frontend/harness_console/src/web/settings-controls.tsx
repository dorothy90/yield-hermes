import { useId, type ReactNode } from 'react'
import { Check } from 'lucide-react'
import type { ApplyTiming } from './settings-model'

const timings: Record<ApplyTiming, string> = { now: '즉시 적용', 'next-chat': '새 대화부터 적용' }

interface ItemProps { title: string; timing: ApplyTiming; description?: string; error?: unknown; children?: ReactNode }

/** Related settings drawn as rows of one box. */
export const SettingsGroup = ({ children }: { children: ReactNode }) => <div className="settings-group">{children}</div>

function ItemHead({ title, timing, titleId, error }: Omit<ItemProps, 'children'> & { titleId?: string }) {
  return <>
    <div className="settings-item-head"><h3 id={titleId}>{title}</h3><span className="settings-timing" data-timing={timing}>{timings[timing]}</span></div>
    {Boolean(error) && <SaveError/>}
  </>
}

const SaveError = () => <p role="alert" className="settings-error">저장하지 못했어요. 잠시 후 다시 시도해 주세요.</p>

/** One setting. `error` is its failed save, `control` sits beside the text instead of under it. */
export function SettingsItem({ children, control, ...item }: ItemProps & { titleId?: string; control?: ReactNode }) {
  const text = <>
    <ItemHead {...item}/>
    {item.description && <p className="settings-hint">{item.description}</p>}
    {children}
  </>
  return control
    ? <section className="settings-item settings-split"><div>{text}</div>{control}</section>
    : <section className="settings-item">{text}</section>
}

export function ToggleItem({ checked, onChange, ...item }: Omit<ItemProps, 'children'> & { checked: boolean; onChange: (next: boolean) => void }) {
  const id = useId()
  return <SettingsItem {...item} titleId={id} control={
    <button type="button" role="switch" className="settings-switch" aria-labelledby={id} aria-checked={checked} onClick={() => onChange(!checked)}/>}/>
}

export interface Choice<T> { value: T; title: string; description?: string; art?: ReactNode }

/** Radio buttons drawn as preview cards, rows (`lines` puts title and description side by side) or one segmented bar. `value` null selects none. */
export function Choices<T extends string | number>({ label, look, value, options, onChange }: {
  label: string; look: 'cards' | 'rows' | 'lines' | 'segments'; value: T | null; options: readonly Choice<T>[]; onChange: (value: T) => void
}) {
  const name = useId()
  return <div role="radiogroup" aria-label={label} className={`settings-choices settings-${look}`}>
    {options.map(option => <label key={option.value}>
      <input type="radio" name={name} checked={option.value === value} onChange={() => onChange(option.value)}/>
      {option.art && <span className="settings-choice-art">{option.art}</span>}
      <span className="settings-choice-text"><strong>{option.title}</strong>{option.description && <small>{option.description}</small>}</span>
      {look !== 'segments' && <span className="settings-choice-mark" aria-hidden="true"><Check size={12} strokeWidth={3}/></span>}
    </label>)}
  </div>
}

/** Stands in for a pane's content until its data is there. */
export function LoadState({ query }: { query: { isError: boolean; refetch: () => unknown } }) {
  return query.isError
    ? <p role="alert" className="settings-error">설정을 불러오지 못했어요. <button type="button" onClick={() => void query.refetch()}>다시 시도</button></p>
    : <p role="status" className="settings-hint">불러오는 중…</p>
}

function Wafer({ x, y, r }: { x: number; y: number; r: number }) {
  return <g transform={`translate(${x} ${y})`}>
    <circle r={r} fill="#e4e4e7" stroke="#a1a1aa"/>
    <path d={`M${-r * .65} 0H${r * .65}M0 ${-r * .65}V${r * .65}`} stroke="#a1a1aa"/>
    <circle cx={r * .32} cy={-r * .32} r={r * .18} fill="#71717a"/>
    <rect x={-r * .65} y={r + 5} width={r * 1.3} height={5} rx={2.5} fill="#d4d4d8"/>
  </g>
}
const Line = ({ x, y, width, dark }: { x: number; y: number; width: number; dark?: boolean }) =>
  <rect x={x} y={y} width={width} height={5} rx={2.5} fill={dark ? '#71717a' : '#d4d4d8'}/>

export const DrawerPreview = () => <svg viewBox="0 0 327 190" aria-hidden="true">
  <rect width="327" height="190" rx="6" fill="#f4f4f5"/>
  <rect x="18" y="15" width="291" height="160" rx="8" fill="#fff" stroke="#d4d4d8"/>
  <rect x="95" y="29" width="82" height="17" rx="8.5" fill="#ededf0"/>
  <Line x={33} y={59} width={137}/><Line x={33} y={72} width={113}/>
  <rect x="33" y="88" width="100" height="23" rx="5" fill="#f4f4f5"/><Line x={42} y={97} width={10} dark/><Line x={58} y={97} width={63} dark/>
  <Line x={33} y={124} width={130}/><Line x={33} y={137} width={86}/>
  <path d="M192 15h109a8 8 0 0 1 8 8v144a8 8 0 0 1-8 8H192z" fill="#fafafa" stroke="#a1a1aa"/>
  <Line x={204} y={28} width={48} dark/><path d="M192 43h117" stroke="#e4e4e7"/>
  <Wafer x={223} y={69} r={17}/><Wafer x={278} y={69} r={17}/><Wafer x={223} y={122} r={17}/><Wafer x={278} y={122} r={17}/>
</svg>

export const InlinePreview = () => <svg viewBox="0 0 327 190" aria-hidden="true">
  <rect width="327" height="190" rx="6" fill="#f4f4f5"/>
  <rect x="18" y="15" width="291" height="160" rx="8" fill="#fff" stroke="#d4d4d8"/>
  <rect x="211" y="26" width="82" height="16" rx="8" fill="#ededf0"/>
  <Line x={34} y={53} width={180}/>
  <rect x="32" y="67" width="263" height="75" rx="6" fill="#fafafa" stroke="#e4e4e7"/>
  <Wafer x={66} y={98} r={20}/><Wafer x={131} y={98} r={20}/><Wafer x={196} y={98} r={20}/><Wafer x={261} y={98} r={20}/>
  <Line x={34} y={153} width={218}/><Line x={34} y={164} width={136}/>
</svg>
