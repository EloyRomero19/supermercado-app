import { prefersReducedMotion } from './layoutAnimation'

/**
 * En la app instalada, la barra de estado del móvil (hora, batería) toma el color de
 * <meta name="theme-color">, blanco. Los velos oscuros de los modales y paneles solo cubren la
 * página: arriba quedaba una franja blanca sobre el fondo oscurecido, que al cerrar saltaba como un
 * corte. Aquí la barra se oscurece y se aclara A LA VEZ que el velo, con su mismo tono.
 *
 * Cada velo lleva data-overlay="opacidad" (0.45 el normal, como --overlay en index.css). Mientras
 * esté en pantalla y no cerrándose (data-state="closed" de Radix), la barra toma el color de la tinta
 * con esa opacidad sobre el blanco de fondo.
 */

const BASE = [255, 255, 255] // --background
const INK = [29, 27, 28] // --foreground (#1d1b1c), el color del velo
const DURATION = 150 // lo que tardan los velos en aparecer y desvanecerse

function overlayOpacity(): number {
  let opacity = 0
  for (const el of document.querySelectorAll<HTMLElement>('[data-overlay]')) {
    if (el.dataset.state === 'closed') continue
    opacity = Math.max(opacity, Number(el.dataset.overlay) || 0)
  }
  return opacity
}

function color(opacity: number): string {
  const [r, g, b] = BASE.map((base, i) => Math.round(base + (INK[i] - base) * opacity))
  return `rgb(${r}, ${g}, ${b})`
}

/** Empieza a seguir los velos. Devuelve cómo dejar de hacerlo. */
export function syncThemeColorWithOverlays(): () => void {
  const meta = document.querySelector<HTMLMetaElement>('meta[name="theme-color"]')
  if (!meta) return () => {}
  const original = meta.content
  let shown = 0
  let goal = 0
  let frame = 0

  const update = () => {
    const target = overlayOpacity()
    if (target === goal) return
    goal = target
    cancelAnimationFrame(frame)
    const from = shown
    const start = performance.now()
    const duration = prefersReducedMotion() ? 0 : DURATION
    const step = (now: number) => {
      const t = duration ? Math.min(1, (now - start) / duration) : 1
      shown = from + (target - from) * t
      meta.content = shown === 0 ? original : color(shown)
      if (t < 1) frame = requestAnimationFrame(step)
    }
    frame = requestAnimationFrame(step)
  }

  // Los velos aparecen (se montan) y se cierran (cambia su data-state): se mira en cada cambio
  const observer = new MutationObserver(update)
  observer.observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['data-state'] })
  return () => {
    observer.disconnect()
    cancelAnimationFrame(frame)
    meta.content = original
  }
}
