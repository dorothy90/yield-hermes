import { createContext, useCallback, useContext, type RefCallback } from 'react'

export interface InlineMapAnchor { resultId: string; sessionId: string; element: HTMLElement }

/** Registers a map link of the turn; the returned function takes it back. */
export const InlineMapAnchors = createContext<((anchor: InlineMapAnchor) => () => void) | null>(null)

/** The ref that marks where a map link stands in its answer; null outside an answer. */
export function useInlineMapAnchor(resultId: string, sessionId: string): RefCallback<HTMLElement> | null {
  const register = useContext(InlineMapAnchors)
  const ref = useCallback((element: HTMLElement | null) => {
    if (element && register) return register({ resultId, sessionId, element })
  }, [register, resultId, sessionId])
  return register && ref
}
