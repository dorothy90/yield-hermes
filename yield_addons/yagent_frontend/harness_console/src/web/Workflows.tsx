import './Workflows.css'

export function WorkflowsPage({ fetcher: _fetcher }: { fetcher: typeof fetch }) {
  return (
    <section className="workflow-studio-host" aria-label="워크플로 스튜디오">
      <p className="workflow-studio-mock" role="note">모의 화면: 단계 실행은 실제 에이전트가 아닌 서버의 모의 응답입니다.</p>
      <iframe
        className="workflow-studio-frame"
        src="/workflow-studio/index.html"
        title="Y-Agent 워크플로 스튜디오"
        allow="clipboard-read; clipboard-write"
      />
    </section>
  )
}
