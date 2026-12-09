import { createRoot } from 'react-dom/client'
import type { HermesWebOptions } from './HermesWebApp'
import '../hermes/styles.css'
import './web.css'
declare global { interface Window { hermesWebOptions?: HermesWebOptions } }
export function resetEmployeeStorage() {
 const marker=document.querySelector<HTMLMetaElement>('meta[name="yield-employee"]')?.content
 if (!marker) return
 if (localStorage.getItem('yield-employee') !== marker || sessionStorage.getItem('yield-employee') !== marker) {
   localStorage.clear()
   sessionStorage.clear()
   localStorage.setItem('yield-employee',marker)
   sessionStorage.setItem('yield-employee',marker)
 }
}
export const sameOriginConnection: NonNullable<HermesWebOptions['resolver']> = async ({location:page}) => {
 const url=new URL('/api/ws',page)
 url.protocol=page.protocol==='https:' ? 'wss:' : 'ws:'
 return {url:url.href}
}
export async function mount() {
 // Store modules read persisted values at import time, so import the app only after isolation.
 resetEmployeeStorage()
 const viewer=new URLSearchParams(location.search).get('matrix_viewer')
 if (viewer !== null) {
   const {matrixArtifactPath}=await import('./matrix-panel-bridge')
   const {YieldTableArtifactFrame}=await import('../hermes/components/assistant-ui/embeds/frame-embed')
   const {ArtifactPresentationProvider}=await import('./artifact-presentation')
   const src=matrixArtifactPath(viewer)
   createRoot(document.getElementById('root')!).render(src ? <ArtifactPresentationProvider fetcher={window.hermesWebOptions?.fetcher ?? fetch}><YieldTableArtifactFrame src={src} title="웨이퍼 맵">{null}</YieldTableArtifactFrame></ArtifactPresentationProvider> : <p role="alert">유효하지 않은 아티팩트 링크입니다.</p>)
   return
 }
 let options=window.hermesWebOptions ?? {}
 if (import.meta.env.DEV && !options.resolver) options=await import('./dev-connection').then(module => module.devConnectionOptions())
 options={...options,resolver:options.resolver ?? sameOriginConnection}
 const {HermesWebApp}=await import('./HermesWebApp')
 createRoot(document.getElementById('root')!).render(<HermesWebApp {...options}/>)
}
