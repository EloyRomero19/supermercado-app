import { flushSync } from 'react-dom'

/**
 * Animaciones de la lista al apuntar y quitar, con la técnica FLIP (First, Last, Invert, Play):
 * se apunta dónde está cada pieza ANTES del cambio, React aplica el cambio, se mira dónde ha
 * quedado DESPUÉS y cada pieza se pinta primero donde estaba y se desliza a su sitio nuevo.
 *
 * Solo se animan transform y opacity: el navegador las hace en la tarjeta gráfica, sin volver a
 * calcular la página en cada fotograma, así que van fluidas también en móviles modestos.
 *
 * Las piezas se marcan con data-flip="clave única" (una fila, una ficha, un título de sección…).
 * No se anidan: si una pieza marcada estuviera dentro de otra, se movería dos veces.
 * - Lo que ya estaba y cambia de sitio: se desliza.
 * - Lo que se va: una copia suya se desvanece donde estaba (el original ya no existe).
 * - Lo que llega: aparece. Las filas (data-flip="row:…"), con su dibujo dando un saltito y, si se
 *   pide, con una franja de limón que se apaga (lo recién apuntado).
 */

export function prefersReducedMotion(): boolean {
  return typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches
}

const EASE_OUT = 'cubic-bezier(0.22, 1, 0.36, 1)'
const FLIP_ID = 'flip'
/** Más que esto no se desliza: un salto largo (la lista encoge mucho de golpe) se ve caótico */
const MAX_SLIDE = 96

type Piece = { el: HTMLElement; rect: DOMRect }

function snapshot(): Map<string, Piece> {
  const pieces = new Map<string, Piece>()
  for (const el of document.querySelectorAll<HTMLElement>('[data-flip]')) {
    pieces.set(el.dataset.flip as string, { el, rect: el.getBoundingClientRect() })
  }
  return pieces
}

/** Copia de una pieza que ya no está, puesta donde estaba, para animar su salida */
function ghost({ el, rect }: Piece): HTMLElement {
  const copy = el.cloneNode(true) as HTMLElement
  copy.removeAttribute('data-flip')
  copy.setAttribute('aria-hidden', 'true')
  Object.assign(copy.style, {
    position: 'absolute',
    left: `${rect.left + window.scrollX}px`,
    top: `${rect.top + window.scrollY}px`,
    width: `${rect.width}px`,
    height: `${rect.height}px`,
    margin: '0',
    listStyle: 'none',
    pointerEvents: 'none',
    // Por debajo del buscador y la barra de pestañas, que van fijos encima
    zIndex: '20',
  })
  document.body.append(copy)
  return copy
}

type Options = {
  /** Las filas que llegan se marcan con una franja de limón que se apaga (lo recién apuntado) */
  highlight?: boolean
  /** Fila cuyo dibujo ya va volando al contador (flyToCounter): su copia se va sin él */
  flown?: string
}

/** Aplica un cambio de estado de React animando la lista. Sin "reducir movimiento". */
export function animateLayout(update: () => void, { highlight = false, flown }: Options = {}) {
  if (prefersReducedMotion()) {
    update()
    return
  }
  // ANTES: dónde se ve cada pieza (si estaba a medio deslizar, donde se ve en ese momento)
  const before = snapshot()
  // flushSync: React pinta el cambio YA, para poder medir el DESPUÉS
  flushSync(update)
  const after = snapshot()

  for (const [key, { el, rect: seen }] of after) {
    const old = before.get(key)
    if (old) {
      // Lo que no se ha movido sigue como iba (también si estaba a medio deslizar): un cambio que
      // no le afecta, como el eco en tiempo real de lo que acabamos de hacer, no lo interrumpe
      if (Math.abs(old.rect.left - seen.left) < 1 && Math.abs(old.rect.top - seen.top) < 1) continue
      // Si se mueve otra vez, el deslizamiento nuevo sale de donde se veía y llega a su sitio real
      for (const a of el.getAnimations()) if (a.id === FLIP_ID) a.cancel()
      const rect = el.getBoundingClientRect()
      let dx = old.rect.left - rect.left
      let dy = old.rect.top - rect.top
      // Si viene de lejos, solo hace el último tramo y aparece con un fundido
      const distance = Math.hypot(dx, dy)
      const far = distance > MAX_SLIDE
      if (far) {
        dx = (dx * MAX_SLIDE) / distance
        dy = (dy * MAX_SLIDE) / distance
      }
      const from: Keyframe = { transform: `translate(${dx}px, ${dy}px)` }
      const to: Keyframe = { transform: 'none' }
      if (far) {
        from.opacity = 0.3
        to.opacity = 1
      }
      const move = el.animate([from, to], {
        duration: 260,
        easing: EASE_OUT,
        fill: 'backwards',
      })
      move.id = FLIP_ID
    } else if (key.startsWith('row:')) {
      enterRow(el, highlight)
    } else {
      // Lo demás que llega (una ficha, un título de sección…), un poco después de que se haga sitio.
      // «No falta nada», cuando ya ha llegado al contador el dibujo de lo último que se quitó
      el.animate([{ opacity: 0, transform: 'scale(0.96)' }, { opacity: 1, transform: 'none' }], {
        duration: 220,
        delay: key === 'empty' ? 380 : 120,
        easing: EASE_OUT,
        fill: 'backwards',
      })
    }
  }

  for (const [key, piece] of before) {
    if (after.has(key)) continue
    const copy = ghost(piece)
    if (key === `row:${flown}`) copy.querySelector<HTMLElement>('[data-drawing]')?.style.setProperty('visibility', 'hidden')
    const out = copy.animate([{ opacity: 1, transform: 'none' }, { opacity: 0, transform: key.startsWith('tile:') ? 'scale(0.9)' : 'none' }], {
      duration: 100,
      easing: 'ease-out',
      fill: 'forwards',
    })
    out.finished.then(() => copy.remove(), () => copy.remove())
  }
}

/** Una fila nueva: aparece en su sitio, su dibujo da un saltito y, si se pide, la franja de limón */
function enterRow(row: HTMLElement, highlight: boolean) {
  row.animate([{ opacity: 0, transform: 'translateY(-6px)' }, { opacity: 1, transform: 'none' }], {
    duration: 240,
    delay: 60,
    easing: EASE_OUT,
    fill: 'backwards',
  })
  row.querySelector('[data-drawing]')?.animate(
    [{ transform: 'scale(0.6)' }, { transform: 'scale(1.08)', offset: 0.6 }, { transform: 'none' }],
    { duration: 340, delay: 60, easing: EASE_OUT, fill: 'backwards' },
  )
  if (!highlight) return
  // La franja es una capa aparte detrás del contenido (la fila lleva "isolate"): solo cambia su
  // opacidad, que es lo más barato de animar
  const wash = document.createElement('span')
  wash.setAttribute('aria-hidden', 'true')
  wash.className = 'pointer-events-none absolute inset-y-0 -inset-x-2 -z-10 rounded-lg bg-highlight'
  row.append(wash)
  const fade = wash.animate([{ opacity: 0.65 }, { opacity: 0.65, offset: 0.3 }, { opacity: 0 }], {
    duration: 1300,
    delay: 60,
    easing: 'ease-out',
    fill: 'both',
  })
  fade.finished.then(() => wash.remove(), () => wash.remove())
}

/**
 * Al quitar una fila: su dibujo sube en curva hasta «Faltan N» y el contador se lo traga.
 * Devuelve cuándo ha llegado (para que el número cambie justo entonces), o null si no se anima.
 * Si el contador queda fuera de la pantalla (lista desplazada), sube hasta el borde de arriba.
 */
export function flyToCounter(rowKey: string): Promise<void> | null {
  if (prefersReducedMotion()) return null
  const drawing = document.querySelector<HTMLElement>(`[data-flip="${rowKey}"] [data-drawing]`)
  const counter = document.querySelector<HTMLElement>('[data-counter]')
  const source = drawing?.querySelector('img')
  if (!drawing || !counter || !source) return null

  const from = drawing.getBoundingClientRect()
  const target = counter.getBoundingClientRect()
  const img = document.createElement('img')
  img.src = source.currentSrc || source.src
  img.alt = ''
  img.setAttribute('aria-hidden', 'true')
  Object.assign(img.style, {
    position: 'absolute',
    left: `${from.left + window.scrollX}px`,
    top: `${from.top + window.scrollY}px`,
    width: `${from.width}px`,
    height: `${from.height}px`,
    margin: '0',
    pointerEvents: 'none',
    zIndex: '45',
  })
  document.body.append(img)

  // Curva de Bézier: sale hacia arriba y cae sobre el número, encogiendo
  const fx = from.left + from.width / 2
  const fy = from.top + from.height / 2
  const tx = target.left + Math.min(target.width, 60) / 2
  const ty = Math.max(target.top + target.height / 2, 12)
  const cx = (fx + tx) / 2
  const cy = Math.min(fy, ty) - 32
  const frames: Keyframe[] = []
  const steps = 16
  for (let i = 0; i <= steps; i++) {
    const t = i / steps
    const e = t < 0.5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2
    const x = (1 - e) ** 2 * fx + 2 * (1 - e) * e * cx + e ** 2 * tx
    const y = (1 - e) ** 2 * fy + 2 * (1 - e) * e * cy + e ** 2 * ty
    frames.push({
      transform: `translate(${x - fx}px, ${y - fy}px) scale(${1 - 0.65 * e}) rotate(${-10 * Math.sin(t * Math.PI)}deg)`,
      opacity: t > 0.75 ? 1 - (t - 0.75) / 0.25 : 1,
    })
  }
  const flight = img.animate(frames, { duration: 380, easing: 'linear', fill: 'forwards' })
  return flight.finished.then(
    () => img.remove(),
    () => img.remove(),
  )
}
