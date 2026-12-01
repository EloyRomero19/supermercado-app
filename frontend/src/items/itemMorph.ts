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
 */

function rowOf(itemId: string): HTMLElement | null {
  return document.querySelector<HTMLElement>(`[data-item-row="${CSS.escape(itemId)}"]`)
}

/** La fila con los nombres de las piezas que viajan */
function nameForMorph(row: HTMLElement) {
  row.style.viewTransitionName = 'item-sheet'
  for (const part of row.querySelectorAll<HTMLElement>('[data-morph]')) part.style.viewTransitionName = `item-${part.dataset.morph}`
}

/** La fila como siempre: su nombre de antes y sus piezas sin nombre */
function restore(row: HTMLElement, rowName: string) {
  row.style.viewTransitionName = rowName
  for (const part of row.querySelectorAll<HTMLElement>('[data-morph]')) part.style.viewTransitionName = ''
}

/** Abre el modal de un producto haciendo crecer su fila. `open`: el cambio de estado de React. */
export function morphOpen(itemId: string, open: () => void) {
  const row = rowOf(itemId)
  if (!canAnimateTransitions() || !row) {
    open()
    return
  }
  const rowName = row.style.viewTransitionName
  // Foto de antes: la fila con los nombres. Foto de después: el modal con ellos, la fila sin ellos.
  nameForMorph(row)
  startTypedTransition(() => {
    restore(row, rowName)
    // flushSync: React pinta el modal YA, antes de que el navegador haga la foto de después
    flushSync(open)
  }, 'item-open')
}

/** Cierra el modal devolviéndolo a su fila. Si la fila ya no está, el modal se desvanece. */
export function morphClose(itemId: string, close: () => void) {
  if (!canAnimateTransitions()) {
    close()
    return
  }
  const row = rowOf(itemId)
  const rowName = row?.style.viewTransitionName ?? ''
  // Foto de antes: la fila sin nombre, así queda en el fondo (bajo el velo) y no aparece una copia
  // suya fundiéndose encima de la lista mientras el panel vuelve
  if (row) row.style.viewTransitionName = 'none'
  const transition = startTypedTransition(() => {
    flushSync(close)
    if (row) nameForMorph(row)
  }, 'item-close')
  // Acabada la animación, la fila vuelve a ser una fila normal
  transition.finished.finally(() => row && restore(row, rowName))
}
