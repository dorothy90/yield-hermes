import { useEffect } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import type { HermesGateway } from '@/api/client'
import { localShowReasoning, setShowReasoningFromConfig } from '@/store/reasoning-disclosure'
import { $gatewayState } from '@/store/session'
import type { HermesConfig } from '@/types/hermes'
import {
  mergeConfig, writePersonal, type ConfigPatch, type LearningItem, type LearningPending, type MemoryCard, type ModelRef,
  type ModelSettings,
} from './settings-model'
import { requestJson, YIELD_API } from './yield-api'

export interface SettingsConfig {
  display?: HermesConfig['display']
  memory?: { memory_enabled?: unknown; user_profile_enabled?: unknown }
  compression?: { enabled?: unknown }
  approvals?: { mode?: unknown }
  delegation?: { max_concurrent_children?: unknown }
  auxiliary?: { background_review?: { enabled?: unknown } }
}
const settingsKey = (name: string) => ['y-agent', 'settings', name] as const
const configKey = settingsKey('config')

export function useSettingsConfig(fetcher: typeof fetch) {
  return useQuery({ queryKey: configKey, queryFn: ({ signal }) => requestJson<SettingsConfig>(fetcher, '/api/config', 'GET', undefined, signal) })
}

/** Sends only what changed: the server merges it over config.yaml. */
const putConfig = (fetcher: typeof fetch, config: ConfigPatch) => requestJson(fetcher, '/api/config', 'PUT', { config })

interface SettingChange {
  patch: ConfigPatch
  /** Saves `patch` by another route than PUT /api/config. */
  send?: () => Promise<unknown>
}

/** Shows a change at once, saves it, and puts the old value back when that fails. */
export function useSettingSave(fetcher: typeof fetch) {
  const client = useQueryClient()
  return useMutation({
    mutationKey: configKey,
    scope: { id: 'y-agent-settings' }, // Two quick changes to one setting are saved in order.
    mutationFn: ({ patch, send }: SettingChange) => send ? send() : putConfig(fetcher, patch),
    onMutate: async ({ patch }) => {
      await client.cancelQueries({ queryKey: configKey })
      const before = client.getQueryData<SettingsConfig>(configKey)
      client.setQueryData<SettingsConfig>(configKey, config => config && mergeConfig(config, patch))
      return before
    },
    onError: (_error, _change, before) => { client.setQueryData(configKey, before) },
    onSettled: () => {
      // A read during another save would show that setting's old value.
      if (client.isMutating({ mutationKey: configKey }) === 1) void client.invalidateQueries({ queryKey: configKey })
    },
  })
}

/** The stock transcript hides reasoning by this store, which nothing else in Y-Agent feeds. */
export function useReasoningVisibility(fetcher: typeof fetch) {
  const config = useSettingsConfig(fetcher).data
  useEffect(() => { if (config) setShowReasoningFromConfig(localShowReasoning(config.display)) }, [config])
}

/** `config.set` also stops the open session from streaming reasoning, which PUT /api/config cannot. */
export function reasoningChange(
  show: boolean, config: SettingsConfig, { fetcher, gateway, sessionId }: { fetcher: typeof fetch; gateway: HermesGateway; sessionId: string | null },
): SettingChange {
  // `/reasoning` saves this key, and it outranks the plain one.
  const override = config.display?.platforms?.cli?.show_reasoning === undefined ? null
    : { platforms: { cli: { show_reasoning: show } } }
  return {
    patch: { display: { show_reasoning: show, ...override } },
    send: async () => {
      if ($gatewayState.get() === 'open') {
        await gateway.request('config.set', { key: 'reasoning', value: show ? 'show' : 'hide', session_id: sessionId ?? undefined })
      } else {
        await putConfig(fetcher, { display: { show_reasoning: show } })
      }
      if (override) await putConfig(fetcher, { display: override })
    },
  }
}

const MODELS = '/harness/settings/models'
export function useModels(fetcher: typeof fetch) {
  return useQuery({ queryKey: settingsKey('models'), queryFn: ({ signal }) => requestJson<ModelSettings>(fetcher, MODELS, 'GET', undefined, signal) })
}
export function useModelSave(fetcher: typeof fetch) {
  const client = useQueryClient()
  return useMutation({
    mutationFn: (change: { main?: ModelRef; fallbacks?: ModelRef[] }) => requestJson(fetcher, MODELS, 'PUT', change),
    onSettled: () => client.invalidateQueries({ queryKey: settingsKey('models') }),
  })
}

/** `default` is the profile at the root of the employee's own HERMES_HOME. */
const SOUL = '/api/profiles/default/soul'
interface Soul { content: string; exists: boolean }
/** Hermes seeds its identity only into a missing or empty file, so this menu must not be what first fills it. */
export const canEditSoul = (soul: Soul) => soul.exists && soul.content.trim() !== ''

export function useSoul(fetcher: typeof fetch) {
  return useQuery({ queryKey: settingsKey('soul'), queryFn: ({ signal }) => requestJson<Soul>(fetcher, SOUL, 'GET', undefined, signal) })
}
export function usePersonalSave(fetcher: typeof fetch) {
  const client = useQueryClient()
  return useMutation({
    mutationFn: async (text: string) => {
      const latest = await requestJson<Soul>(fetcher, SOUL) // The file may have changed since the menu read it.
      if (!canEditSoul(latest)) throw new Error('SOUL.md is missing')
      const content = writePersonal(latest.content, text)
      await requestJson(fetcher, SOUL, 'PUT', { content })
      client.setQueryData<Soul>(settingsKey('soul'), { content, exists: true })
    },
  })
}

const NODE = '/api/learning/node'
interface GraphNode { id: string; label: string; kind: string; memorySource?: MemoryCard['source'] }

export function useMemories(fetcher: typeof fetch) {
  return useQuery({ queryKey: settingsKey('memories'), queryFn: async ({ signal }): Promise<MemoryCard[]> => {
    const { nodes } = await requestJson<{ nodes: GraphNode[] }>(fetcher, '/api/learning/graph', 'GET', undefined, signal)
    return nodes.flatMap(({ id, label, kind, memorySource }) => kind === 'memory' && memorySource ? [{ id, label, source: memorySource }] : [])
  } })
}
export function useMemoryText(fetcher: typeof fetch, id: string) {
  return useQuery({ queryKey: [...settingsKey('memory'), id], queryFn: async ({ signal }) =>
    (await requestJson<{ content: string }>(fetcher, `${NODE}?id=${encodeURIComponent(id)}`, 'GET', undefined, signal)).content })
}
/** `content: null` deletes. Either change gives the memories new ids, so the list is read again, also after a refusal. */
export function useMemoryChange(fetcher: typeof fetch) {
  const client = useQueryClient()
  return useMutation({
    mutationFn: ({ id, content }: { id: string; content: string | null }) => content === null
      ? requestJson(fetcher, NODE, 'DELETE', { id }) : requestJson(fetcher, NODE, 'PUT', { id, content }),
    onSettled: () => client.invalidateQueries({ queryKey: settingsKey('memories') }),
  })
}

const PENDING = `${YIELD_API}/learning/pending`
/** Polled: the review that proposes a skill finishes after its answer was delivered. */
export function useLearningPending(fetcher: typeof fetch) {
  return useQuery({ queryKey: settingsKey('learning'), refetchInterval: 30_000,
    queryFn: async ({ signal }) => {
      const pending = await requestJson<Partial<LearningPending>>(fetcher, PENDING, 'GET', undefined, signal)
      // The sidebar reads this on every screen, so an unexpected answer must be a failed load, not a crash.
      if (!pending.gates || !Array.isArray(pending.items)) throw new Error('Unexpected learning list')
      return pending as LearningPending
    } })
}
/** Pending until the list is read again, so a decided item cannot be decided twice. */
export function useLearningDecision(fetcher: typeof fetch) {
  const client = useQueryClient()
  return useMutation({
    mutationFn: ({ item, decision }: { item: LearningItem; decision: 'approve' | 'reject' }) =>
      requestJson(fetcher, `${PENDING}/${item.subsystem}/${item.id}/${decision}`, 'POST'),
    onSettled: () => client.invalidateQueries({ queryKey: settingsKey('learning') }),
  })
}
