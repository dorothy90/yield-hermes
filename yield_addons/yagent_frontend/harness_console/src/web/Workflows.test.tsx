import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it } from 'vitest'
import { WorkflowsPage } from './Workflows'

afterEach(() => {
  cleanup()
})

describe('WorkflowsPage', () => {
  it('renders the embedded OpenBot workflow studio frame', () => {
    render(<WorkflowsPage fetcher={globalThis.fetch} />)
    const frame = screen.getByTitle('Y-Agent 워크플로 스튜디오') as HTMLIFrameElement
    expect(frame.tagName).toBe('IFRAME')
    expect(frame.getAttribute('src')).toBe('/workflow-studio/index.html')
    expect(screen.getByRole('note').textContent).toContain('모의')
  })
})
