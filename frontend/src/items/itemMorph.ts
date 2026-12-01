import { flushSync } from 'react-dom'
import { canAnimateTransitions, startTypedTransition } from '@/lib/viewTransition'

/**
 * La fila de un producto se convierte en su modal (y al cerrar, el modal vuelve a ser la fila).
 *
 * Con View Transitions el navegador hace una "foto" antes y otra después del cambio, y anima de una
 * a otra cada pieza que tenga el mismo view-transition-name en las dos. Aquí hay tres piezas que
 * viajan, y en el modal (items/ItemDialog) llevan su nombre fijo:
 * - item-sheet: la fila entera (el <li>, con «···») crece hasta ser el panel del modal;
 * - item-drawing: el dibujo del producto (data-morph="drawing") vuela hasta su sitio en el modal;
 * - item-name: el nombre (data-morph="name") vuela hasta ser el título.
 * Un nombre solo puede estar UNA vez en la página: por eso la fila los lleva solo en la foto en la
 * que el modal no está (antes de abrir, después de cerrar) y se los quitamos en la otra.
 * El <li> ya tiene su propio nombre (para viajar desde «Utilizado recientemente»): se guarda y se
 * le devuelve al terminar. Cómo se mueve cada pieza (tiempos, el saltito…) está en index.css.
 *
 * Si se toca otra cosa mientras aún se anima (abrir y cerrar muy rápido), la animación en curso
 * se termina de golpe y el cambio nuevo se hace sin animar: dos animaciones a la vez se pisan.
 */

/** La animación en marcha, si hay una */
let current: ViewTransition | null = null

function track(transition: ViewTransition, cleanup: () => void) {
  current = transition
  // Si se corta (skipTransition), "ready" falla: es lo esperado, no un error
  transition.ready.catch(() => {})
  transition.finished.finally(() => {
    cleanup()
    if (current === transition) current = null
  })
}

/**
 * Termina sin más la animación en curso y espera a que su cambio esté hecho (si no, ese cambio
 * podría llegar DESPUÉS del nuevo). Devuelve si había una.
 */
async function finishCurrent(): Promise<boolean> {
  const running = current
  if (!running) return false
  running.skipTransition()
  await running.updateCallbackDone.catch(() => {})
  return true
}

function rowOf(itemId: string): HTMLElement | null {
  return document.querySelector<HTMLElement>(`[data-item-row="${CSS.escape(itemId)}"]`)
}

/** La fila con los nombres de las piezas que viajan */
function nameForMorph(row: HTMLElement) {
  row.style.viewTransitionName = 'item-sheet'
  // Sin la clase "tile" (index.css): esa forma de animar es para el viaje fila ↔ ficha, no para el modal
  row.style.setProperty('view-transition-class', 'none')
  for (const part of row.querySelectorAll<HTMLElement>('[data-morph]')) part.style.viewTransitionName = `item-${part.dataset.morph}`
}

/** La fila como siempre: su nombre de antes y sus piezas sin nombre */
function restore(row: HTMLElement, rowName: string) {
  row.style.viewTransitionName = rowName
  row.style.removeProperty('view-transition-class')
  for (const part of row.querySelectorAll<HTMLElement>('[data-morph]')) part.style.viewTransitionName = ''
}

/** Abre el modal de un producto haciendo crecer su fila. `open`: el cambio de estado de React. */
export async function morphOpen(itemId: string, open: () => void) {
  const interrupted = await finishCurrent()
  const row = rowOf(itemId)
  // Con un modal ya abierto habría dos item-sheet a la vez y el navegador cancelaría la animación
  const dialogOpen = document.querySelector('[data-item-dialog]') !== null
  if (interrupted || dialogOpen || !canAnimateTransitions() || !row) {
    open()
    return
  }
  const rowName = row.style.viewTransitionName
  // Foto de antes: la fila con los nombres. Foto de después: el modal con ellos, la fila sin ellos.
  nameForMorph(row)
  const transition = startTypedTransition(() => {
    restore(row, rowName)
    // flushSync: React pinta el modal YA, antes de que el navegador haga la foto de después
    flushSync(open)
  }, 'item-open')
  track(transition, () => restore(row, rowName))
}

/** Cierra el modal devolviéndolo a su fila. Termina cuando acaba la animación. */
export async function morphClose(itemId: string, close: () => void): Promise<void> {
  const interrupted = await finishCurrent()
  const row = rowOf(itemId)
  if (interrupted || !canAnimateTransitions() || !row) {
    close()
    return
  }
  const rowName = row.style.viewTransitionName
  // Foto de antes: la fila sin nombre, así queda en el fondo (bajo el velo) y no aparece una copia
  // suya fundiéndose encima de la lista mientras el panel vuelve
  row.style.viewTransitionName = 'none'
  const transition = startTypedTransition(() => {
    flushSync(close)
    nameForMorph(row)
  }, 'item-close')
  // Acabada la animación, la fila vuelve a ser una fila normal
  track(transition, () => restore(row, rowName))
  await transition.finished
}

/**
 * "Quitar de la lista" desde el modal: el modal vuelve a su fila (el cierre de siempre) y, ya
 * posada, la fila sale de la lista con su animación de siempre. Dos movimientos que ya se conocen,
 * uno detrás de otro: se ve qué se ha quitado y nada se funde encima de la lista.
 */
export async function morphRemove(itemId: string, close: () => void, remove: () => void) {
  await morphClose(itemId, close)
  // Un respiro antes de quitarla: se ve posarse la fila y luego irse. Y hace falta: si la animación
  // de quitar empieza en el mismo fotograma en que acaba el cierre, el navegador no llega a hacer
  // la foto de la fila y esta desaparece de golpe en vez de viajar a «Utilizado recientemente».
  await new Promise((resolve) => setTimeout(resolve, 90))
  remove()
}
