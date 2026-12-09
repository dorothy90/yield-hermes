import{r as f,t as B,j as d}from"./markdown-BNdhDDpw.js";import{_ as R}from"./index-C1ou8G9Q.js";import{b as M}from"./frame-embed-VO1mlZkV.js";import{guessEmbeddedLanguages as $,isSpecialLang as F,getSingletonHighlighter as U,createOnigurumaEngine as I,bundledLanguages as K}from"./index-B6lHJvE-.js";import{d as G,D as q,S as J}from"./mermaid-GHXKKRXX-CUKpCfy7.js";import"./artifact-presentation-Dk9fZttU.js";import"./yield-api-B6rtLhq6.js";import"./matrix-panel-bridge-De-8Tmuq.js";import"./index-CG9VjDwF.js";var H=Object.prototype.hasOwnProperty;function _(e,t,r){for(r of e.keys())if(b(r,t))return r}function b(e,t){var r,n,i;if(e===t)return!0;if(e&&t&&(r=e.constructor)===t.constructor){if(r===Date)return e.getTime()===t.getTime();if(r===RegExp)return e.toString()===t.toString();if(r===Array){if((n=e.length)===t.length)for(;n--&&b(e[n],t[n]););return n===-1}if(r===Set){if(e.size!==t.size)return!1;for(n of e)if(i=n,i&&typeof i=="object"&&(i=_(t,i),!i)||!t.has(i))return!1;return!0}if(r===Map){if(e.size!==t.size)return!1;for(n of e)if(i=n[0],i&&typeof i=="object"&&(i=_(t,i),!i)||!b(n[1],t.get(i)))return!1;return!0}if(r===ArrayBuffer)e=new Uint8Array(e),t=new Uint8Array(t);else if(r===DataView){if((n=e.byteLength)===t.byteLength)for(;n--&&e.getInt8(n)===t.getInt8(n););return n===-1}if(ArrayBuffer.isView(e)){if((n=e.byteLength)===t.byteLength)for(;n--&&e[n]===t[n];);return n===-1}if(!r||typeof e=="object"){n=0;for(r in e)if(H.call(e,r)&&++n&&!H.call(t,r)||!(r in t)||!b(e[r],t[r]))return!1;return Object.keys(t).length===n}}return e!==e&&t!==t}var A=e=>{const t=f.useRef(e);return e!==t.current&&!b(e,t.current)&&(t.current=e),t.current},Q=(e,t,r)=>{const n=Date.now();clearTimeout(t.current.timeoutId);const i=Math.max(0,t.current.nextAllowedTime-n);t.current.timeoutId=setTimeout(()=>{e().catch(console.error),t.current.nextAllowedTime=n+r},i)},z="plaintext",E=e=>e==null?[]:Array.isArray(e)?e:[e],W=e=>e==null?null:typeof e=="string"?`s:${e}`:`o:${e.name}::${e.scopeName}`,k=e=>{const t=new Set,r=[];for(const n of e){const i=W(n);i==null||t.has(i)||(t.add(i),r.push(n))}return r},X=(e,t)=>e==null?!1:typeof e=="string"?e in t:typeof e.name=="string"&&typeof e.scopeName=="string",Y=(e,t)=>F(e)||t.includes(e)?e:z,Z=(e,t,r,n)=>{const i=E(t),s=E(n),p=[...i,...s];let u=z,m;if(e==null||typeof e=="string"&&!e.trim())return{languageId:u,langsToLoad:k([...s,...i])};if(typeof e=="object")u=e.name,m=e;else{const o=e.toLowerCase(),l=a=>a?.toLowerCase()===o,c=p.find(a=>typeof a=="object"&&a!=null&&!!(l(a.name)||l(a.scopeName)||l(a.scopeName?.split(".").pop())||a.aliases?.some(l)||a.fileTypes?.some(l)));c?(u=c.name||e,m=c):r?.[e]?(u=r[e],m=r[e]):(u=e,m=e)}return{languageId:u,langsToLoad:k([m,...s,...i])}},N=e=>typeof e=="object"&&e!==null&&"tokenColors"in e&&Array.isArray(e.tokenColors);function ee(e){const t=N(e),r=typeof e=="object"&&e!==null&&!t,n=typeof e=="object"&&e!==null&&!t&&Object.entries(e).some(([i,s])=>i.trim()!==""&&(typeof s=="string"&&s.trim()!==""||N(s)));return r?{isMultiTheme:!0,themeId:n?`multi-${Object.values(e).map(s=>(typeof s=="string"?s:s?.name)||"custom").sort().join("-")}`:"multi-default",multiTheme:n?e:null,themesToLoad:n?Object.values(e):[]}:{isMultiTheme:!1,themeId:typeof e=="string"?e:e?.name||"custom",singleTheme:e,themesToLoad:[e]}}function te(e=1){return{name:"react-shiki:line-numbers",code(t){if(this.addClassToHast(t,"has-line-numbers"),this.addClassToHast(t,"rs-has-line-numbers"),e!==1){const r=t.properties?.style||"",n=r?`${r}; --line-start: ${e}`:`--line-start: ${e}`;t.properties={...t.properties,style:n}}},line(t){return this.addClassToHast(t,"line-numbers"),this.addClassToHast(t,"rs-line-number"),t}}}var O={light:"github-light",dark:"github-dark"},ne=(e,t)=>e.isMultiTheme?{themes:e.multiTheme??O,defaultColor:t.defaultColor,cssVariablePrefix:t.cssVariablePrefix}:{theme:e.singleTheme??O.dark},re=e=>{const t=[...e.transformers||[]];return e.showLineNumbers&&t.push(te(e.startingLineNumber)),t},ie=({languageId:e,resolvedTheme:t,options:r})=>{const{defaultColor:n,cssVariablePrefix:i,showLineNumbers:s,startingLineNumber:p,transformers:u,...m}=r;return{lang:e,...ne(t,r),...m,transformers:re(r)}},se=(e,t,r)=>{const n=r.getBundledLanguages();return $(e).flatMap(i=>n[i]??[])},oe=(e,t,r,n={},i)=>{const[s,p]=f.useState(null),u=A(t),m=A(r),o=A(n),{languageId:l,langsToLoad:c}=f.useMemo(()=>Z(u,o.customLanguages,o.langAlias,o.preloadLanguages),[u,o.customLanguages,o.preloadLanguages,o.langAlias]),a=f.useMemo(()=>ee(m),[m]),{themesToLoad:y}=a,T=f.useRef({nextAllowedTime:0,timeoutId:void 0}),L=f.useMemo(()=>ie({languageId:l,resolvedTheme:a,options:o}),[l,a,o]);return f.useEffect(()=>{let v=!0;const x=async()=>{if(!l)return;const g=o.highlighter?o.highlighter:await i(c,y,o.engine);if(!o.highlighter){const h=se(e,l,g);h.length>0&&await g.loadLanguage(...h)}const C=Y(l,g.getLoadedLanguages()),j={...L,lang:C};if(v){const h=o.outputFormat==="html"?g.codeToHtml(e,j):B(g.codeToHast(e,j),{jsx:d.jsx,jsxs:d.jsxs,Fragment:d.Fragment});p(h)}},{delay:w}=o;return w?Q(x,T,w):x().catch(console.error),()=>{v=!1,clearTimeout(T.current.timeoutId)}},[e,L,o.delay,o.highlighter,c,y]),s};function D(e,{insertAt:t}={}){if(!e||typeof document>"u")return;const r=document.head||document.getElementsByTagName("head")[0],n=document.createElement("style");n.type="text/css",t==="top"&&r.firstChild?r.insertBefore(n,r.firstChild):r.appendChild(n),n.styleSheet?n.styleSheet.cssText=e:n.appendChild(document.createTextNode(e))}D(`@layer base {
  .rs-root {
    position: relative;
  }
  .rs-default-styles pre {
    overflow: auto;
    border-radius: 0.5rem;
    padding-left: 1.5rem;
    padding-right: 1.5rem;
    padding-top: 1.25rem;
    padding-bottom: 1.25rem;
  }
  .rs-language-label {
    position: absolute;
    right: 0.75rem;
    top: 0.5rem;
    font-family: monospace;
    font-size: 0.75rem;
    letter-spacing: -0.05em;
    color: rgba(107, 114, 128, 0.85);
  }
}
`);D(`@layer base {
  .line-numbers::before,
  .rs-line-number::before {
    counter-increment: line-number;
    content: counter(line-number);
    display: inline-flex;
    justify-content: flex-end;
    align-items: flex-start;
    box-sizing: content-box;
    min-width: var(--rs-line-numbers-width, 2ch);
    padding-left: var(--rs-line-numbers-padding-left, 2ch);
    padding-right: var(--rs-line-numbers-padding-right, 2ch);
    color: var(--rs-line-numbers-foreground, rgba(107, 114, 128, 0.6));
    font-size: var(--rs-line-numbers-font-size, inherit);
    font-weight: var(--rs-line-numbers-font-weight, inherit);
    line-height: var(--rs-line-numbers-line-height, inherit);
    font-family: var(--rs-line-numbers-font-family, inherit);
    opacity: var(--rs-line-numbers-opacity, 1);
    user-select: none;
    pointer-events: none;
  }
  .has-line-numbers,
  .rs-has-line-numbers {
    counter-reset: line-number calc(var(--line-start, 1) - 1);
    --rs-line-numbers-foreground: var(--line-numbers-foreground, rgba(107, 114, 128, 0.5));
    --rs-line-numbers-width: var(--line-numbers-width, 2ch);
    --rs-line-numbers-padding-left: var(--line-numbers-padding-left, 0ch);
    --rs-line-numbers-padding-right: var(--line-numbers-padding-right, 2ch);
    --rs-line-numbers-font-size: var(--line-numbers-font-size, inherit);
    --rs-line-numbers-font-weight: var(--line-numbers-font-weight, inherit);
    --rs-line-numbers-line-height: var(--line-numbers-line-height, inherit);
    --rs-line-numbers-font-family: var(--line-numbers-font-family, inherit);
    --rs-line-numbers-opacity: var(--line-numbers-opacity, 1);
  }
}
`);var ae=e=>f.forwardRef(({language:t,theme:r,delay:n,transformers:i,defaultColor:s,cssVariablePrefix:p,addDefaultStyles:u=!0,style:m,langStyle:o,className:l,langClassName:c,showLanguage:a=!0,showLineNumbers:y=!1,startingLineNumber:T=1,children:L,as:v="pre",customLanguages:x,preloadLanguages:w,...g},C)=>{const j={delay:n,transformers:i,customLanguages:x,preloadLanguages:w,showLineNumbers:y,defaultColor:s,cssVariablePrefix:p,startingLineNumber:T,...g},h=typeof t=="object"?t.name||null:t?.trim()||null,S=e(L,t,r,j),V=typeof S=="string";return d.jsxs(v,{ref:C,"data-testid":"shiki-container",className:M("rs-root","not-prose",u&&"rs-default-styles",l),style:m,id:"shiki-container",children:[a&&h?d.jsx("span",{className:M("rs-language-label",c),style:o,id:"language-label",children:h}):null,V?d.jsx("div",{dangerouslySetInnerHTML:{__html:S}}):S]})});async function le(e,t,r){const n=e.filter(i=>X(i,K));return await U({langs:n,themes:t,engine:r??I(R(()=>import("./wasm-Ck_ssClF.js"),[]))})}var P=(e,t,r,n={})=>oe(e,t,r,n,le);ae(P);function ye({language:e,lines:t}){const r=f.useMemo(()=>t.map(s=>s.text).join(`
`),[t]),n=f.useMemo(()=>[G(t.map(s=>s.kind))],[t]);return P(r,e,J,{defaultColor:"light-dark()",transformers:n})??d.jsx(q,{lines:t})}export{ye as default};
