import { useEffect, useRef } from 'react'
import type { BinMap, WaferMap } from './defect-wafers-api'

const COLORS: Record<string, string> = { p: '#dcdcdc', f: '#111111' }
const PIXEL_RATIO = 2

function BinMapCanvas({ map, size }: { map: BinMap; size: number }) {
  const ref = useRef<HTMLCanvasElement>(null)
  const pixels = size * PIXEL_RATIO
  useEffect(() => {
    const context = ref.current?.getContext('2d')
    if (!context) return
    const columns = map.grid[0].length
    const side = pixels / Math.max(columns, map.grid.length)
    const left = (pixels - columns * side) / 2
    const top = (pixels - map.grid.length * side) / 2
    context.clearRect(0, 0, pixels, pixels)
    map.grid.forEach((line, row) => [...line].forEach((die, col) => {
      if (die === '.') return
      context.fillStyle = COLORS[die]
      context.fillRect(left + col * side, top + row * side, side * 0.92, side * 0.92)
    }))
  }, [map, pixels])
  return <canvas aria-hidden="true" ref={ref} width={pixels} height={pixels}/>
}

const EMPTY_LABEL = { missing: '맵 없음', unavailable: '맵을 볼 수 없음', loading: '' }

/** One wafer's map, or what stands in its place while there is none. */
export function WaferMapSlot({ wafer, size }: { wafer: WaferMap; size: number }) {
  return <span className="defect-map" data-status={wafer.status} style={{ width: size }}>
    {wafer.map ? <BinMapCanvas map={wafer.map} size={size}/> : size >= 100 && EMPTY_LABEL[wafer.status]}
  </span>
}
