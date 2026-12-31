/** The settings menu's rules, without React or network. */

export type ApplyTiming = 'now' | 'next-chat'
export interface ModelRef { provider: string; model: string; label?: string }
export interface ModelSettings { current: ModelRef; fallbacks: ModelRef[]; choices: ModelRef[] }
export interface MemoryCard { id: string; label: string; source: 'memory' | 'profile' }

export const modelKey = (ref: ModelRef) => JSON.stringify([ref.provider, ref.model])

/* 개인 지침: one block at the end of SOUL.md. Everything outside it is Hermes' or the company's text. */

export const PERSONAL_LIMIT = 2000
const START = '<!-- yagent:personal:start -->'
const END = '<!-- yagent:personal:end -->'
const HEADING = '## 개인 지침\n아래는 사용자의 개인 선호다. 회사 지침·Yield 도구 계약과 충돌하면 회사 지침을 따른다.\n\n'

/** `rest` is the file without personal blocks. Only a stray marker line goes: the text after it stays in `rest`. */
function splitSoul(soul: string) {
  const rest: string[] = []
  let block: string[] | null = null
  let personal = ''
  for (const line of soul.split(/(?<=\n)/)) {
    const marker = line.trim()
    if (marker === START) {
      if (block) rest.push(...block)
      block = []
    } else if (marker === END) {
      if (block) personal = block.join('')
      block = null
    } else {
      (block ?? rest).push(line)
    }
  }
  if (block) rest.push(...block)
  return { rest: rest.join('').trimEnd(), personal: personal.replaceAll('\r\n', '\n') }
}

export const stripBlock = (soul: string) => splitSoul(soul).rest

export function readPersonal(soul: string): string {
  const { personal } = splitSoul(soul)
  return (personal.startsWith(HEADING) ? personal.slice(HEADING.length) : personal).trim()
}

export function cleanPersonal(text: string): string {
  let clean = text.replaceAll('\r\n', '\n')
  // Removing one marker can join the halves of another.
  while (clean.includes(START) || clean.includes(END)) clean = clean.replaceAll(START, '').replaceAll(END, '')
  return clean.trim().slice(0, PERSONAL_LIMIT).trimEnd()
}

export function writePersonal(soul: string, text: string): string {
  const rest = stripBlock(soul)
  const personal = cleanPersonal(text)
  return personal ? `${rest}\n\n${START}\n${HEADING}${personal}\n${END}\n` : `${rest}\n`
}

/* 말투: the built-in personalities that suit work. */

export const PERSONALITIES = [
  { value: '', title: '기본', description: '따로 정하지 않아요' },
  { value: 'concise', title: '간결하게', description: '짧게 핵심만 답해요' },
  { value: 'technical', title: '기술적으로 자세히', description: '정확한 기술 정보를 자세히 답해요' },
  { value: 'teacher', title: '쉽게 풀어서', description: '예를 들어 차근차근 설명해요' },
  { value: 'helpful', title: '친절하게', description: '친근한 말투로 도와줘요' },
]

/** The stored personality, and the choices with a row for one the menu does not offer. */
export function personalityChoices(stored: unknown) {
  const name = String(stored ?? '').trim().toLowerCase()
  const current = ['none', 'default', 'neutral'].includes(name) ? '' : name
  const known = PERSONALITIES.some(({ value }) => value === current)
  return { current, options: known ? PERSONALITIES
    : [...PERSONALITIES, { value: current, title: `사용자 지정 (${current})`, description: '다른 곳에서 고른 말투예요' }] }
}

/* 명령 실행 승인 */

export type ApprovalChoice = 'manual' | 'smart'

/** As Hermes reads it: YAML's bare `off` arrives as false, and an unknown mode asks every time. */
export function approvalMode(stored: unknown): ApprovalChoice | 'off' {
  const mode = String(stored).trim().toLowerCase()
  if (mode === 'off' || mode === 'false') return 'off'
  return mode === 'smart' ? 'smart' : 'manual'
}

/* 작업 위임 */

export const DELEGATION_CHOICES = [1, 2, 3, 4, 5]
export const clampDelegation = (count: number) => Math.min(5, Math.max(1, Math.round(count)))

/* 학습 승인: skill and memory writes Hermes staged until the employee decides. */

export type LearningSubsystem = 'skills' | 'memory'
export interface LearningItem {
  id: string; subsystem: LearningSubsystem; action: string; target: string; origin: string
  /** Seconds since 1970. */
  created_at: number
  summary: string; preview: string; preview_truncated: boolean
}
export interface LearningPending { gates: Record<LearningSubsystem, boolean>; items: LearningItem[] }

export const learningSubsystems: Record<LearningSubsystem, string> = { skills: '스킬', memory: '기억' }
const learningActions: Record<LearningSubsystem, Record<string, string>> = {
  skills: {
    create: '생성', edit: '전체 수정', patch: '부분 수정', delete: '삭제', write_file: '파일 추가·수정', remove_file: '파일 삭제', batch: '여러 변경',
  },
  memory: { add: '추가', patch: '수정', replace: '교체', remove: '삭제', batch: '여러 변경' },
}
const learningOrigins: Record<string, string> = { background_review: '자동 제안', foreground: '대화 중 요청' }
const memoryTargets: Record<string, string> = { memory: '업무 기억', user: '내 정보' }

/** A value the menu does not know is shown as it is, not as a guess. */
export const learningActionLabel = (subsystem: LearningSubsystem, action: string) => learningActions[subsystem][action] ?? action
export const learningOriginLabel = (origin: string) => learningOrigins[origin] ?? origin
export const learningTargetLabel = ({ subsystem, target }: Pick<LearningItem, 'subsystem' | 'target'>) =>
  subsystem === 'memory' ? memoryTargets[target] ?? target : target

/* config.yaml values */

export type ConfigPatch = { [key: string]: unknown }

/** A switch that is on unless config.yaml turns it off. */
export const isOn = (value: unknown) => !(value === false || value === 0 || value === 'false')

const isSection = (value: unknown): value is ConfigPatch => typeof value === 'object' && value !== null && !Array.isArray(value)

/** Merges the way PUT /api/config does, so a control shows its new value before the server answers. */
export function mergeConfig<T extends object>(config: T, patch: ConfigPatch): T {
  const merged = { ...config } as ConfigPatch
  for (const [key, value] of Object.entries(patch)) {
    const current = merged[key]
    merged[key] = isSection(current) && isSection(value) ? mergeConfig(current, value) : value
  }
  return merged as T
}
