import { useEffect, useRef } from 'react'
import { tilePixels, type WaferTile } from './wafer-tiles'

let scratch: HTMLCanvasElement | undefined

/** One wafer at about `size` CSS pixels. Each die is a whole square of the bitmap, so CSS only ever scales it down. */
export function WaferCanvas({ tile, palette, size }: { tile: WaferTile; palette: Uint32Array; size: number }) {
  const ref = useRef<HTMLCanvasElement>(null)
  useEffect(() => {
    const canvas = ref.current!
    scratch ??= document.createElement('canvas')
    const { rows, cols } = tile
    const die = Math.max(1, Math.ceil(size * Math.min(window.devicePixelRatio || 1, 2) / Math.max(rows, cols)))
    scratch.width = cols
    scratch.height = rows
    canvas.width = cols * die
    canvas.height = rows * die
    const source = scratch.getContext('2d')
    const target = canvas.getContext('2d')
    if (!source || !target) return
    const image = source.createImageData(cols, rows)
    new Uint32Array(image.data.buffer).set(tilePixels(tile, palette))
    source.putImageData(image, 0, 0)
    target.imageSmoothingEnabled = false
    target.drawImage(scratch, 0, 0, canvas.width, canvas.height)
  }, [tile, palette, size])
  return <canvas ref={ref} aria-hidden="true"/>
}
