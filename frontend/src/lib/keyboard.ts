import { useEffect, useState } from 'react'

export type KeyboardState = {
  /** Cuánto tapa el teclado por abajo (px): lo que hay que subir lo que va pegado abajo */
  inset: number
  /** Alto de lo que se ve de verdad (px), sin el teclado; null si no se sabe */
  visibleHeight: number | null
}

const CLOSED: KeyboardState = { inset: 0, visibleHeight: null }

/**
 * La cuenta, aparte para poder probarla. `innerHeight` es el alto de la página (el "layout
 * viewport", al que se pegan los `position: fixed`); el visual viewport es lo que se ve: en el
 * iPhone, con el teclado abierto, es más bajo y puede estar desplazado hacia abajo (offsetTop).
 * Lo que queda por debajo de lo que se ve es lo que tapa el teclado.
 */
export function keyboardInset(innerHeight: number, viewport: { height: number; offsetTop: number }): number {
  return Math.max(0, Math.round(innerHeight - viewport.height - viewport.offsetTop))
}

/**
 * Cuánto tapa el teclado. En el iPhone el teclado no encoge la página, se pone encima (Safari no
 * entiende `interactive-widget` de index.html): sin esto, lo que va pegado abajo queda detrás.
 * En Android la página ya se encoge y `inset` vale 0.
 *
 * Solo escucha mientras `active` (p. ej. con el campo enfocado o el panel abierto): así, ampliar
 * la página con dos dedos, que también encoge lo que se ve, no mueve nada.
 */
export function useKeyboard(active: boolean): KeyboardState {
  const [state, setState] = useState<KeyboardState>(CLOSED)
  useEffect(() => {
    const viewport = window.visualViewport
    if (!active || !viewport) return
    const update = () => setState({ inset: keyboardInset(window.innerHeight, viewport), visibleHeight: Math.round(viewport.height) })
    update()
    viewport.addEventListener('resize', update)
    viewport.addEventListener('scroll', update)
    return () => {
      viewport.removeEventListener('resize', update)
      viewport.removeEventListener('scroll', update)
      setState(CLOSED)
    }
  }, [active])
  return state
}
