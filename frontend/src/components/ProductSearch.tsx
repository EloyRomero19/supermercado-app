import { Plus, Search, X } from 'lucide-react'
import { useEffect, useId, useRef, useState } from 'react'
import type { Item, Product } from '@/api/types'
import { CatalogRow } from '@/components/CatalogRow'
import { Skeleton } from '@/components/ui/skeleton'
import { useKeyboard } from '@/lib/keyboard'
import { matchSearch, submitChoice, type SearchMatches } from '@/products/searchMatches'
import { useProductSearch } from '@/products/useProductSearch'

type Props = {
  /** El producto del catálogo pendiente en la lista, si lo está */
  pendingOf: (productId: number) => Item | undefined
  /** El producto escrito a mano con ese nombre pendiente en la lista, si lo está */
  pendingCustom: (name: string) => Item | undefined
  onAdd: (product: Product) => void
  onTake: (item: Item) => void
  /** Apuntar lo escrito tal cual, aunque no esté en el catálogo */
  onAddCustom: (name: string) => void
}

/**
 * Buscador fijo abajo, a mano del pulgar (encima de la barra de pestañas). Al escribir, los
 * resultados suben en filas: con «+» si se puede apuntar (un toque lo añade) o «Apuntado» si ya
 * está (un toque lo quita). Solo salen los productos cuyo nombre empieza por lo escrito; lo escrito
 * tal cual es UNA FILA MÁS al final (con su dibujo, adivinado por las palabras), que no sale si
 * coincide exactamente con un producto. Si nada empieza así, solo se ve esa fila.
 * Tras elegir, el campo se vacía.
 */
export function ProductSearch({ pendingOf, pendingCustom, onAdd, onTake, onAddCustom }: Props) {
  // Publica su alto (--search-bar-height) para que los avisos salgan justo encima (index.css)
  const barRef = useRef<HTMLDivElement>(null)
  useEffect(() => {
    const bar = barRef.current
    if (!bar) return
    const root = document.documentElement
    const observer = new ResizeObserver(() => root.style.setProperty('--search-bar-height', `${bar.offsetHeight}px`))
    observer.observe(bar)
    return () => {
      observer.disconnect()
      root.style.removeProperty('--search-bar-height')
    }
  }, [])
  // En el iPhone el teclado tapa lo que va pegado abajo (ver lib/keyboard): mientras se escribe,
  // la barra se pone justo encima del teclado (la de pestañas queda detrás, su hueco sobra) y los
  // resultados no pasan de lo que se ve. También lo saben los avisos (--keyboard-inset, index.css).
  const [focused, setFocused] = useState(false)
  const keyboard = useKeyboard(focused)
  useEffect(() => {
    const root = document.documentElement
    root.style.setProperty('--keyboard-inset', `${keyboard.inset}px`)
    return () => {
      root.style.removeProperty('--keyboard-inset')
    }
  }, [keyboard.inset])
  const keyboardOpen = keyboard.inset > 0
  // Lo que se ve, menos el campo (4.5rem: h-12 + py-3) y un margen bajo la barra de estado
  const resultsMaxHeight =
    keyboardOpen && keyboard.visibleHeight !== null
      ? `min(30rem, calc(${keyboard.visibleHeight}px - 4.5rem - env(safe-area-inset-top) - 1rem))`
      : undefined

  const [query, setQuery] = useState('')
  // Enter o "+" pulsado mientras aún se busca (el debounce más la red): se guarda el texto y se
  // apunta en cuanto llegan sus resultados. Antes no pasaba nada y parecía que la app no respondía.
  // Es una ref y no estado: no se pinta, solo se consulta al llegar los resultados.
  const queuedSubmit = useRef<string | null>(null)

  const done = () => {
    setQuery('')
    queuedSubmit.current = null
  }
  // Enter o "+": lo que coincide exactamente; si no, el primero que se ve; si no, tal cual
  const commit = (name: string, found: SearchMatches) => {
    const product = submitChoice(found)
    if (product) {
      if (!pendingOf(product.id)) onAdd(product)
    } else if (!pendingCustom(name)) {
      onAddCustom(name)
    }
    done()
  }

  const search = useProductSearch(query, (settledQuery, products) => {
    if (queuedSubmit.current === settledQuery) commit(settledQuery, matchSearch(settledQuery, products))
  })
  const inputId = useId()
  const resultsId = useId()
  const text = query.trim()
  const open = text.length > 0

  const ready = search.status === 'done' || search.status === 'error'
  const matches = matchSearch(text, search.products)
  const { shown, exact } = matches
  // Si no queda nada, solo se ve la fila de apuntarlo tal cual
  const showCustom = ready && open && !exact

  const pick = (product: Product) => {
    const pending = pendingOf(product.id)
    if (pending) onTake(pending)
    else onAdd(product)
    done()
  }
  const pickCustom = () => {
    const pending = pendingCustom(text)
    if (pending) onTake(pending)
    else onAddCustom(text)
    done()
  }
  const submit = () => {
    if (!text) return
    if (search.status === 'loading') queuedSubmit.current = text
    else commit(text, matches)
  }

  const pendingText = showCustom ? pendingCustom(text) : undefined
  const customRow = showCustom && (
    <CatalogRow
      key="custom"
      pending={pendingText !== undefined}
      // Si ya está apuntado, con el nombre guardado (no como se ha tecleado ahora)
      name={pendingText?.name ?? text}
      categoryName={pendingText?.categoryName ?? null}
      note={pendingText ? null : 'Apuntar tal cual'}
      quantity={pendingText?.quantity}
      label={pendingText ? `${pendingText.name} ya está en la lista. Toca para quitarlo` : `Apuntar «${text}» tal cual, aunque no esté en el catálogo`}
      onClick={pickCustom}
    />
  )

  return (
    <>
      {/* Velo detrás de los resultados: tocar fuera los cierra */}
      {open && <button type="button" tabIndex={-1} aria-hidden="true" className="fixed inset-0 z-30 bg-scrim opacity-60" onClick={done} />}

      <div
        ref={barRef}
        className="bottom-above-tabbar fixed inset-x-0 z-30 lg:left-(--rail-width)"
        style={keyboardOpen ? { bottom: keyboard.inset } : undefined}
      >
        <div className="mx-auto w-full max-w-4xl rounded-t-2xl border-t bg-card shadow-float lg:mx-8 lg:w-auto xl:mx-auto">
          {open && (
            <div
              id={resultsId}
              className="max-h-[min(30rem,55dvh)] overflow-y-auto overscroll-contain px-4 pt-4 pb-1"
              style={resultsMaxHeight ? { maxHeight: resultsMaxHeight } : undefined}
            >
              {search.status === 'error' && <p className="pb-3 text-sm text-destructive">{search.error}</p>}

              {search.status === 'loading' && shown.length === 0 ? (
                <div className="flex flex-col gap-3 py-2" aria-hidden="true">
                  {[0, 1, 2].map((i) => (
                    <div key={i} className="flex items-center gap-3">
                      <Skeleton className="size-11 rounded-lg" />
                      <Skeleton className="h-4 w-1/2" />
                    </div>
                  ))}
                </div>
              ) : (
                <>
                  <p className="pb-1 text-sm text-muted-foreground">
                    {shown.length === 0 ? 'No está en el catálogo: se apunta tal cual.' : `Empiezan por «${text}»`}
                  </p>
                  <ul className="divide-y">
                    {shown.map((product) => {
                      const pending = pendingOf(product.id)
                      return (
                        <CatalogRow
                          key={product.id}
                          pending={pending !== undefined}
                          name={product.name}
                          categoryName={product.categoryName}
                          quantity={pending?.quantity}
                          label={pending ? `${product.name} ya está en la lista. Toca para quitarlo` : `Apuntar ${product.name}`}
                          onClick={() => pick(product)}
                        />
                      )
                    })}
                    {customRow}
                  </ul>
                </>
              )}
            </div>
          )}

          {/* aria-live: los lectores de pantalla anuncian el resultado de la búsqueda */}
          <p className="sr-only" aria-live="polite">
            {search.status === 'loading' && 'Buscando…'}
            {search.status === 'done' && (shown.length > 0 ? `${shown.length} en el catálogo` : 'No está en el catálogo')}
          </p>

          <form
            role="search"
            className="flex items-center gap-2.5 px-4 py-3"
            onSubmit={(e) => {
              e.preventDefault()
              submit()
            }}
          >
            <div className="relative min-w-0 flex-1">
              <label htmlFor={inputId} className="sr-only">
                ¿Qué falta?
              </label>
              <Search className="pointer-events-none absolute top-1/2 left-4 size-5 -translate-y-1/2 text-muted-foreground" aria-hidden="true" />
              {/* Safari (iPhone) no hace caso de autocomplete="off": adivina qué es cada campo por su
                  name, id, etiqueta y placeholder, y sin pistas llegaba a ofrecer la tarjeta bancaria.
                  name="q" (el nombre clásico de una búsqueda), role="search" en el form y sin
                  autocorrector le dejan claro que esto es un buscador. */}
              <input
                id={inputId}
                name="q"
                type="search"
                placeholder="Apuntar: leche, pan…"
                autoComplete="off"
                autoCorrect="off"
                spellCheck={false}
                enterKeyHint="done"
                maxLength={120}
                value={query}
                aria-controls={open ? resultsId : undefined}
                aria-expanded={open}
                onChange={(e) => {
                  setQuery(e.target.value)
                  // Si se sigue escribiendo, el "OK" pendiente era para otro texto: se olvida
                  queuedSubmit.current = null
                }}
                onFocus={() => setFocused(true)}
                onBlur={() => setFocused(false)}
                onKeyDown={(e) => e.key === 'Escape' && done()}
                className="h-12 w-full rounded-lg border border-input bg-muted pr-11 pl-12 text-base transition-colors duration-150 outline-none placeholder:text-muted-foreground focus-visible:border-primary focus-visible:bg-background [&::-webkit-search-cancel-button]:hidden"
              />
              {query && (
                <button
                  type="button"
                  aria-label="Borrar la búsqueda"
                  onClick={done}
                  className="absolute top-1/2 right-1 grid size-10 -translate-y-1/2 place-items-center rounded-full text-muted-foreground outline-none hover:text-foreground focus-visible:ring-[3px] focus-visible:ring-ring/50"
                >
                  <X className="size-4" aria-hidden="true" />
                </button>
              )}
            </div>
            <button
              type="submit"
              disabled={!text}
              aria-label={text ? `Apuntar «${text}»` : 'Apuntar (escribe primero qué falta)'}
              className="grid size-12 shrink-0 place-items-center rounded-full bg-primary text-primary-foreground outline-none transition-[background-color,transform] duration-150 hover:bg-primary-hover active:scale-95 focus-visible:ring-[3px] focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-card disabled:opacity-40"
            >
              <Plus className="size-6" strokeWidth={2.75} aria-hidden="true" />
            </button>
          </form>
        </div>
      </div>
    </>
  )
}
