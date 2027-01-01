import { useState, type ReactNode, type RefObject } from 'react'
import { useStore } from '@nanostores/react'
import { Bookmark, Box, ChevronDown, GraduationCap, MessageSquareText, MessagesSquare, Monitor, Settings, ShieldCheck, X } from 'lucide-react'
import { Dialog } from 'radix-ui'
import type { HermesGateway } from '@/api/client'
import { localShowReasoning } from '@/store/reasoning-disclosure'
import { $galleryMode, setGalleryMode } from './gallery-state'
import {
  canEditSoul, reasoningChange, useLearningDecision, useLearningPending, useMemories, useMemoryChange, useMemoryText,
  useModels, useModelSave, usePersonalSave, useSettingSave, useSettingsConfig, useSoul, type SettingsConfig,
} from './settings-api'
import { Choices, DrawerPreview, InlinePreview, LoadState, SettingsGroup, SettingsItem, ToggleItem } from './settings-controls'
import {
  approvalMode, clampDelegation, DELEGATION_CHOICES, isOn, learningActionLabel, learningOriginLabel, learningSubsystems,
  learningTargetLabel, modelKey, PERSONAL_LIMIT, personalityChoices, readPersonal,
  type ApprovalChoice, type ConfigPatch, type LearningItem, type MemoryCard, type ModelRef, type ModelSettings,
} from './settings-model'
import './Settings.css'

interface PaneProps {
  fetcher: typeof fetch
  gateway: HermesGateway
  sessionId: string | null
  /** 개인 지침 being typed; null shows the saved text. Kept while the dialog is closed or on another category. */
  draft: string | null
  setDraft: (draft: string | null) => void
}

const mapViews = [
  { value: 'drawer', title: '서랍으로 보기', description: '답변에는 링크만 두고 오른쪽 서랍에서 봐요', art: <DrawerPreview/> },
  { value: 'inline', title: '답변 안에서 보기', description: '답변 속에 맵을 바로 보여 줘요', art: <InlinePreview/> },
] as const

function ViewPane(props: PaneProps) {
  return <>
    <SettingsItem title="웨이퍼 맵 보기" timing="now">
      <Choices label="웨이퍼 맵 보기" look="cards" value={useStore($galleryMode)} options={mapViews} onChange={setGalleryMode}/>
    </SettingsItem>
    <WithConfig fetcher={props.fetcher}>{config => <SettingsGroup><ReasoningToggle {...props} config={config}/></SettingsGroup>}</WithConfig>
  </>
}

function WithConfig({ fetcher, children }: { fetcher: typeof fetch; children: (config: SettingsConfig) => ReactNode }) {
  const query = useSettingsConfig(fetcher)
  return query.data ? children(query.data) : <LoadState query={query}/>
}

function ReasoningToggle({ config, ...source }: PaneProps & { config: SettingsConfig }) {
  const save = useSettingSave(source.fetcher)
  return <ToggleItem title="생각 과정 보기" timing="now" description="답변 전에 모델이 생각한 내용을 함께 보여 줘요."
    checked={isOn(localShowReasoning(config.display))} error={save.error}
    onChange={show => save.mutate(reasoningChange(show, config, source))}/>
}

/** A switch for one config.yaml key that is on by default. */
function ConfigToggle({ fetcher, value, patch, title, description }: {
  fetcher: typeof fetch; value: unknown; patch: (on: boolean) => ConfigPatch; title: string; description: string
}) {
  const save = useSettingSave(fetcher)
  return <ToggleItem title={title} timing="next-chat" description={description} checked={isOn(value)} error={save.error}
    onChange={on => save.mutate({ patch: patch(on) })}/>
}

function ModelPane({ fetcher }: PaneProps) {
  const query = useModels(fetcher)
  if (!query.data) return <LoadState query={query}/>
  const { current, choices } = query.data
  if (choices.length > 1) return <ModelPicker fetcher={fetcher} models={query.data}/>
  return <SettingsGroup><SettingsItem title="기본 모델" timing="next-chat">
    <p className="settings-model">현재 모델 · <strong>{current.label ?? (current.model || '확인할 수 없음')}</strong> <span>{current.provider}</span></p>
  </SettingsItem></SettingsGroup>
}

const modelChoice = (ref: ModelRef) => ({ value: modelKey(ref), title: ref.label ?? ref.model, description: ref.provider })

function ModelPicker({ fetcher, models: { current, fallbacks, choices } }: { fetcher: typeof fetch; models: ModelSettings }) {
  const main = useModelSave(fetcher), spare = useModelSave(fetcher)
  const byKey = new Map(choices.map(ref => [modelKey(ref), ref]))
  const slots = fallbacks.length < 2 ? [...fallbacks, null] : fallbacks
  const setFallback = (index: number, key: string) => {
    const next = [...fallbacks]
    next.splice(index, 1, ...(byKey.has(key) ? [byKey.get(key)!] : []))
    spare.mutate({ fallbacks: next.map(({ provider, model }) => ({ provider, model })) })
  }
  const taken = new Set([current, ...fallbacks].map(modelKey))
  return <>
    <SettingsItem title="기본 모델" timing="next-chat" error={main.error}>
      <Choices label="기본 모델" look="rows" value={modelKey(main.isPending && main.variables.main || current)} options={choices.map(modelChoice)}
        onChange={key => { const { provider, model } = byKey.get(key)!; main.mutate({ main: { provider, model } }) }}/>
    </SettingsItem>
    <SettingsItem title="예비 모델" timing="next-chat" error={spare.error} description="기본 모델이 응답하지 않을 때 순서대로 사용해요. 최대 2개예요.">
      <ol className="settings-fallbacks">{slots.map((ref, index) => <li key={ref ? modelKey(ref) : 'empty'}>
        <span>{index + 1}순위</span>
        {ref && !byKey.has(modelKey(ref))
          ? <p className="settings-readonly"><strong>{ref.model}</strong> <span>{ref.provider} · 관리자가 정한 모델</span></p>
          : <select aria-label={`예비 모델 ${index + 1}순위`} value={ref ? modelKey(ref) : ''} disabled={main.isPending || spare.isPending}
              onChange={event => setFallback(index, event.target.value)}>
              <option value="">사용 안 함</option>
              {choices.filter(choice => modelKey(choice) === (ref && modelKey(ref)) || !taken.has(modelKey(choice)))
                .map(choice => <option key={modelKey(choice)} value={modelKey(choice)}>{choice.label ?? choice.model}</option>)}
            </select>}
      </li>)}</ol>
    </SettingsItem>
  </>
}

function TonePane({ fetcher, draft, setDraft }: PaneProps) {
  return <>
    <WithConfig fetcher={fetcher}>{config => <Personality fetcher={fetcher} stored={config.display?.personality}/>}</WithConfig>
    <PersonalInstructions fetcher={fetcher} draft={draft} setDraft={setDraft}/>
  </>
}

function Personality({ fetcher, stored }: { fetcher: typeof fetch; stored: unknown }) {
  const save = useSettingSave(fetcher)
  const { current, options } = personalityChoices(stored)
  return <SettingsItem title="말투" timing="next-chat" error={save.error}>
    <Choices label="말투" look="lines" value={current} options={options}
      onChange={personality => save.mutate({ patch: { display: { personality } } })}/>
  </SettingsItem>
}

function PersonalInstructions({ fetcher, draft, setDraft }: Pick<PaneProps, 'fetcher' | 'draft' | 'setDraft'>) {
  const soul = useSoul(fetcher)
  const save = usePersonalSave(fetcher)
  const saved = soul.data ? readPersonal(soul.data.content) : ''
  const text = draft ?? saved
  const editable = !!soul.data && canEditSoul(soul.data)
  return <SettingsItem title="개인 지침" timing="next-chat" error={save.error} description="모든 대화에서 지켰으면 하는 내용을 적어 주세요. 회사 지침과 다르면 회사 지침을 따라요.">
    {soul.data ? <>
      <div className="settings-field">
        <textarea aria-label="개인 지침" rows={3} maxLength={PERSONAL_LIMIT} disabled={!editable || save.isPending} value={text}
          placeholder="예: 결과는 표로 먼저 보여 주고, 설명은 짧게 해 줘" onChange={event => setDraft(event.target.value)}/>
        <div className="settings-actions">
          <span className="settings-hint">{text.length.toLocaleString()} / {PERSONAL_LIMIT.toLocaleString()}자</span>
          <button type="button" className="settings-primary" disabled={!editable || save.isPending || text.trim() === saved}
            onClick={() => save.mutate(text, { onSuccess: () => setDraft(null) })}>{save.isPending ? '저장 중…' : '저장'}</button>
        </div>
      </div>
      {!editable && <p className="settings-hint">기본 지침 파일이 없어 지금은 편집할 수 없어요</p>}
    </> : <LoadState query={soul}/>}
  </SettingsItem>
}

function MemoryPane({ fetcher }: PaneProps) {
  return <SettingsGroup>
    <WithConfig fetcher={fetcher}>{({ memory }) => <>
      <ConfigToggle fetcher={fetcher} title="기억 사용" description="대화에서 저장한 업무 기억을 다음 대화에도 써요."
        value={memory?.memory_enabled} patch={on => ({ memory: { memory_enabled: on } })}/>
      <ConfigToggle fetcher={fetcher} title="내 정보 기억" description="내 역할이나 선호처럼 나에 관한 내용을 써요."
        value={memory?.user_profile_enabled} patch={on => ({ memory: { user_profile_enabled: on } })}/>
    </>}</WithConfig>
    <Memories fetcher={fetcher}/>
  </SettingsGroup>
}

const memoryGroups: { source: MemoryCard['source']; title: string }[] = [{ source: 'memory', title: '업무 기억' }, { source: 'profile', title: '내 정보' }]

function Memories({ fetcher }: { fetcher: typeof fetch }) {
  const memories = useMemories(fetcher)
  const change = useMemoryChange(fetcher)
  const [openId, setOpenId] = useState<string | null>(null)
  const submit = (id: string, content: string | null) => change.mutate({ id, content }, { onSuccess: () => setOpenId(null) })
  return <SettingsItem title="저장된 기억" timing="next-chat" error={change.error}>
    {!memories.data ? <LoadState query={memories}/>
      : !memories.data.length ? <p className="settings-hint">저장된 기억이 없어요. 대화에서 '기억해 줘'라고 요청하면 여기에 쌓여요.</p>
      : memoryGroups.map(({ source, title }) => {
        const cards = memories.data.filter(card => card.source === source)
        return cards.length > 0 && <section key={source} className="settings-memories" aria-label={title}>
          <h4>{title}</h4>
          <ul>{cards.map(({ id, label }) => <li key={id}>
            <button type="button" className="settings-memory" aria-expanded={openId === id} onClick={() => setOpenId(openId === id ? null : id)}>{label}</button>
            {openId === id && <MemoryEditor fetcher={fetcher} id={id} busy={change.isPending} onSubmit={content => submit(id, content)}/>}
          </li>)}</ul>
        </section>
      })}
  </SettingsItem>
}

function MemoryEditor({ fetcher, id, busy, onSubmit }: { fetcher: typeof fetch; id: string; busy: boolean; onSubmit: (content: string | null) => void }) {
  const saved = useMemoryText(fetcher, id)
  const [draft, setDraft] = useState<string | null>(null)
  const [confirming, setConfirming] = useState(false)
  if (saved.data === undefined) return <LoadState query={saved}/>
  const text = draft ?? saved.data
  return <div className="settings-memory-editor">
    <textarea aria-label="기억 내용" rows={4} disabled={busy} value={text} onChange={event => setDraft(event.target.value)}/>
    {confirming ? <div className="settings-actions" role="group" aria-label="기억 삭제 확인">
      <span>이 기억을 삭제할까요? 되돌릴 수 없어요</span>
      <button type="button" className="settings-secondary" disabled={busy} onClick={() => setConfirming(false)}>취소</button>
      <button type="button" className="settings-primary" disabled={busy} onClick={() => onSubmit(null)}>삭제</button>
    </div> : <div className="settings-actions">
      <button type="button" className="settings-secondary" disabled={busy} onClick={() => setConfirming(true)}>삭제</button>
      <button type="button" className="settings-primary" disabled={busy || !text.trim() || text === saved.data} onClick={() => onSubmit(text)}>저장</button>
    </div>}
  </div>
}

function LearningPane({ fetcher }: PaneProps) {
  const pending = useLearningPending(fetcher)
  return <>
    <WithConfig fetcher={fetcher}>{({ auxiliary }) => <SettingsGroup>
      <ConfigToggle fetcher={fetcher} title="자동 학습 제안" value={auxiliary?.background_review?.enabled}
        patch={on => ({ auxiliary: { background_review: { enabled: on } } })}
        description="대화가 끝난 뒤 다음에 쓸 만한 분석 절차를 찾아 스킬로 제안해요. 승인하기 전에는 저장되지 않아요."/>
    </SettingsGroup>}</WithConfig>
    {pending.data?.gates.skills === false && <GateOffWarning fetcher={fetcher} onSaved={() => void pending.refetch()}/>}
    <SettingsItem title="승인 대기" timing="next-chat" description="승인한 내용만 저장되고, 새 대화부터 쓰여요.">
      {!pending.data ? <LoadState query={pending}/>
        : !pending.data.items.length ? <p className="settings-hint">승인을 기다리는 학습 내용이 없어요.</p>
        : <ul className="settings-pending">{pending.data.items.map(item => <PendingItem key={item.id} fetcher={fetcher} item={item}/>)}</ul>}
    </SettingsItem>
  </>
}

function GateOffWarning({ fetcher, onSaved }: { fetcher: typeof fetch; onSaved: () => void }) {
  const save = useSettingSave(fetcher)
  return <SettingsItem title="스킬 승인" timing="next-chat" error={save.error}>
    <p className="settings-warning">스킬 승인이 꺼져 있어요. 지금은 스킬이 승인 없이 바로 저장돼요.</p>
    <div className="settings-actions">
      <button type="button" className="settings-primary" disabled={save.isPending}
        onClick={() => save.mutate({ patch: { skills: { write_approval: true } } }, { onSuccess: onSaved })}>다시 켜기</button>
    </div>
  </SettingsItem>
}

const pendingTime = new Intl.DateTimeFormat('ko-KR', { dateStyle: 'short', timeStyle: 'short' })
type Decision = 'approve' | 'reject'
const confirmTexts: Record<Decision, string> = {
  approve: '승인하면 이 스킬이 삭제돼요. 되돌릴 수 없어요', reject: '이 제안을 버릴까요? 되돌릴 수 없어요',
}
const decisionErrors: Record<Decision, string> = {
  approve: '저장하지 못했어요. 그 사이 스킬이 바뀌었을 수 있어요. 거절한 뒤 다시 요청해 주세요.',
  reject: '거절하지 못했어요. 잠시 후 다시 시도해 주세요.',
}

function PendingItem({ fetcher, item }: { fetcher: typeof fetch; item: LearningItem }) {
  const { mutate, isPending, isError, variables } = useLearningDecision(fetcher)
  const [showing, setShowing] = useState(false)
  const [confirming, setConfirming] = useState<Decision | null>(null)
  const created = new Date(item.created_at * 1000)
  const decide = (decision: Decision) => { setConfirming(null); mutate({ item, decision }) }
  const busy = isPending ? variables.decision : null
  const buttons: Record<Decision, ReactNode> = {
    approve: <button type="button" className="settings-primary" disabled={isPending}
      onClick={() => confirming || item.action !== 'delete' ? decide('approve') : setConfirming('approve')}>{busy === 'approve' ? '승인 중…' : '승인'}</button>,
    reject: <button type="button" className="settings-secondary" disabled={isPending}
      onClick={() => confirming ? decide('reject') : setConfirming('reject')}>{busy === 'reject' ? '거절 중…' : '거절'}</button>,
  }
  return <li>
    <div className="settings-pending-body">
      <div className="settings-pending-head">
        <span className="settings-chip">{learningSubsystems[item.subsystem]}</span>
        <span>{learningActionLabel(item.subsystem, item.action)}</span>
        <span className="settings-chip">{learningOriginLabel(item.origin)}</span>
        <time dateTime={created.toISOString()}>{pendingTime.format(created)}</time>
      </div>
      <strong className="settings-pending-name">{learningTargetLabel(item)}</strong>
      <p className="settings-hint">{item.summary}</p>
      {showing && <>
        <pre className="settings-pending-preview" tabIndex={0} aria-label="제안 내용">{item.preview}</pre>
        {item.preview_truncated && <p className="settings-hint">내용이 길어 앞부분만 보여 줘요.</p>}
      </>}
      {isError && <p role="alert" className="settings-error">{decisionErrors[variables.decision]}</p>}
    </div>
    <div className="settings-pending-foot">
      <button type="button" className="settings-pending-toggle" aria-expanded={showing} onClick={() => setShowing(!showing)}>{showing ? '내용 접기' : '내용 보기'}<ChevronDown size={14} strokeWidth={1.5} aria-hidden="true"/></button>
      {confirming ? <div className="settings-actions" role="group" aria-label={confirming === 'approve' ? '승인 확인' : '거절 확인'}>
        <span>{confirmTexts[confirming]}</span>
        <button type="button" className="settings-secondary" onClick={() => setConfirming(null)}>취소</button>
        {buttons[confirming]}
      </div> : <div className="settings-actions">{buttons.reject}{buttons.approve}</div>}
    </div>
  </li>
}

function ChatPane({ fetcher }: PaneProps) {
  return <WithConfig fetcher={fetcher}>{({ compression, delegation }) => <SettingsGroup>
    <ConfigToggle fetcher={fetcher} title="긴 대화 요약" value={compression?.enabled} patch={on => ({ compression: { enabled: on } })}
      description="대화가 길어지면 앞부분을 요약해서 이어 가요. 끄면 긴 대화에서 오류가 날 수 있어요."/>
    <Delegation fetcher={fetcher} stored={Number(delegation?.max_concurrent_children)}/>
  </SettingsGroup>}</WithConfig>
}

const delegationChoices = DELEGATION_CHOICES.map(value => ({ value, title: String(value) }))

function Delegation({ fetcher, stored }: { fetcher: typeof fetch; stored: number }) {
  const save = useSettingSave(fetcher)
  const listed = DELEGATION_CHOICES.includes(stored)
  return <SettingsItem title="작업 위임" timing="next-chat" error={save.error} description="큰 작업을 나눠서 동시에 맡길 수 있는 보조 에이전트 수예요."
    control={<Choices label="작업 위임" look="segments" value={listed ? stored : null} options={delegationChoices}
      onChange={count => save.mutate({ patch: { delegation: { max_concurrent_children: clampDelegation(count) } } })}/>}>
    {!listed && Number.isFinite(stored) && <p className="settings-hint">현재 값 <b>{stored}</b>. 1~5 중에서 고르면 바뀌어요.</p>}
  </SettingsItem>
}

const approvals: { value: ApprovalChoice; title: string; description: string }[] = [
  { value: 'manual', title: '매번 확인', description: '위험할 수 있는 명령은 실행 전에 물어봐요.' },
  { value: 'smart', title: '자동 판단', description: '위험도가 낮은 명령은 바로 실행하고, 애매하면 물어봐요.' },
]

function SafetyPane({ fetcher }: PaneProps) {
  return <WithConfig fetcher={fetcher}>{config => <Approvals fetcher={fetcher} stored={config.approvals?.mode}/>}</WithConfig>
}

function Approvals({ fetcher, stored }: { fetcher: typeof fetch; stored: unknown }) {
  const save = useSettingSave(fetcher)
  const mode = approvalMode(stored)
  return <SettingsItem title="명령 실행 승인" timing="now" error={save.error}>
    {mode === 'off' && <p className="settings-warning">승인이 꺼져 있어요. 아래에서 하나를 고르면 다시 켜져요.</p>}
    <Choices label="명령 실행 승인" look="rows" value={mode === 'off' ? null : mode} options={approvals}
      onChange={choice => save.mutate({ patch: { approvals: { mode: choice } } })}/>
  </SettingsItem>
}

const categories = [
  { id: 'view', title: '화면', Icon: Monitor, Pane: ViewPane },
  { id: 'model', title: '모델', Icon: Box, Pane: ModelPane },
  { id: 'tone', title: '말투와 지침', Icon: MessageSquareText, Pane: TonePane },
  { id: 'memory', title: '기억', Icon: Bookmark, Pane: MemoryPane },
  { id: 'learning', title: '학습 승인', Icon: GraduationCap, Pane: LearningPane },
  { id: 'chat', title: '대화', Icon: MessagesSquare, Pane: ChatPane },
  { id: 'safety', title: '안전', Icon: ShieldCheck, Pane: SafetyPane },
] as const
type Category = typeof categories[number]['id']

const PendingCount = ({ count }: { count: number }) =>
  count > 0 && <span className="settings-count" role="img" aria-label={`승인 대기 ${count}건`}>{count}</span>

/** On a narrow screen the categories are one scrolling row. */
const showTab = (tab: HTMLButtonElement | null) => tab?.scrollIntoView?.({ block: 'nearest', inline: 'nearest' })

/** The sidebar's 설정 button and its dialog. The chat stays mounted behind it. */
export function SettingsMenu({ container, ...source }: Pick<PaneProps, 'fetcher' | 'gateway' | 'sessionId'> & { container: RefObject<HTMLElement | null> }) {
  const [category, setCategory] = useState<Category>('view')
  const [draft, setDraft] = useState<string | null>(null)
  const pendingCount = useLearningPending(source.fetcher).data?.items.length ?? 0
  const { title, Pane } = categories.find(({ id }) => id === category)!
  return <Dialog.Root onOpenChange={open => { if (open) setCategory(pendingCount ? 'learning' : 'view') }}>
    <Dialog.Trigger className="web-sidebar-action"><Settings className="web-sidebar-action-icon" size={18} aria-hidden="true"/><span>설정</span><PendingCount count={pendingCount}/></Dialog.Trigger>
    <Dialog.Portal container={container.current}>
      <Dialog.Overlay className="settings-overlay"/>
      <Dialog.Content className="settings-dialog" aria-describedby={undefined}>
        <header><Dialog.Title>설정</Dialog.Title><Dialog.Close className="settings-close" aria-label="설정 닫기"><X size={18} strokeWidth={1.5}/></Dialog.Close></header>
        <div className="settings-body">
          <nav aria-label="설정 분류">{categories.map(({ id, title, Icon }) =>
            <button type="button" key={id} ref={id === category ? showTab : undefined} aria-current={id === category || undefined} onClick={() => setCategory(id)}><Icon size={18} strokeWidth={1.5} aria-hidden="true"/>{title}{id === 'learning' && <PendingCount count={pendingCount}/>}</button>)}</nav>
          <div className="settings-pane" key={category} role="region" aria-label={title}><Pane {...source} draft={draft} setDraft={setDraft}/></div>
        </div>
        <footer><Dialog.Close className="settings-secondary">닫기</Dialog.Close></footer>
      </Dialog.Content>
    </Dialog.Portal>
  </Dialog.Root>
}
