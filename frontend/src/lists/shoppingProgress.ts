/**
 * La barra de debajo de "Faltan N": mide lo que falta sobre el total de la tanda ("Ya tienes 3 de 8")
 * y se va acortando hasta cero.
 *
 * La app no tiene carrito (quitar algo = borrarlo), así que para saber cuánto llevas hace falta
 * un total de referencia: el máximo de cosas que ha tenido la lista desde la última vez que se
 * quedó vacía (una "tanda" de compra). Apuntar algo más sube ese total; quitar no lo baja.
 *
 * El total se guarda en este navegador, por lista: es una comodidad, cada móvil lleva su cuenta.
 * Si el almacenamiento no está disponible, la barra empieza desde lo que haya al abrir la lista.
 */

/** El total al abrir la lista: lo guardado, salvo que ahora haya más (o nada: entonces no hay tanda). */
export function initialPeak(stored: number | null, count: number): number {
  return count === 0 ? 0 : Math.max(stored ?? 0, count)
}

/**
 * El total después de que la lista pase de `previousCount` a `count` cosas. `resuming`: el cambio
 * es un "Deshacer" (vuelve algo que se acababa de quitar), así que sigue la misma tanda aunque la
 * lista se hubiera quedado vacía.
 */
export function nextPeak(peak: number, previousCount: number, count: number, resuming = false): number {
  // Vacía: se mantiene el total para que la barra baje hasta cero antes de quitarse
  if (count === 0) return peak
  // Lo primero que se apunta tras vaciarla empieza una tanda nueva (salvo que se esté deshaciendo)
  if (previousCount === 0 && !resuming) return count
  return Math.max(peak, count)
}

const key = (listId: string) => `shopping-peak:${listId}`

export function loadPeak(listId: string): number | null {
  try {
    const value = Number(localStorage.getItem(key(listId)))
    return Number.isInteger(value) && value > 0 ? value : null
  } catch {
    return null
  }
}

export function savePeak(listId: string, peak: number) {
  try {
    if (peak > 0) localStorage.setItem(key(listId), String(peak))
    else localStorage.removeItem(key(listId))
  } catch {
    // sin almacenamiento: la próxima vez se empieza desde lo que haya
  }
}
