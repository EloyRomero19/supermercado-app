import { Plus } from 'lucide-react'
import { useState, type CSSProperties } from 'react'
import type { NewItem } from '@/api/items'
import type { Item, RecentItem } from '@/api/types'
import { recentKey } from '@/lists/listEvents'
import { tileTransitionName } from '@/lib/viewTransition'
import { productDrawing } from '@/products/drawings'

/** Cuántas se ven de entrada (dos filas de cuatro en el móvil); el resto, con «Ver todas». */
const VISIBLE = 8

type Props = {
  recent: RecentItem[]
  /** Lo pendiente: eso no se repite aquí */
  items: Item[]
  onAdd: (item: NewItem) => void
}

/**
 * «Utilizado recientemente»: lo que se ha apuntado antes, en una rejilla de fichas cuadradas
 * (cuatro por fila en el móvil) con su dibujo, su nombre y un «+» en la esquina. Se ven las 8 más
 * recientes y el resto con «Ver todas»: así la sección ocupa siempre poco y no obliga a bajar.
 * Fichas y no filas: aquí se elige (se reconoce el dibujo sin leer), no se lee.
 * Un toque y vuelve a la lista: la ficha viaja hasta su fila (lib/viewTransition.ts).
 */
export function RecentItems({ recent, items, onAdd }: Props) {
  const [expanded, setExpanded] = useState(false)
  const pending = new Set(items.map((item) => recentKey(item.productId, item.name)))
  const available = recent.filter((r) => !pending.has(recentKey(r.productId, r.name)))
  const visible = expanded ? available : available.slice(0, VISIBLE)

  if (available.length === 0) return null

  return (
    <section aria-labelledby="recent-title">
      <div className="mb-2 flex items-baseline justify-between gap-3">
        <h2 id="recent-title" className="text-sm font-bold">
          Utilizado recientemente
        </h2>
        {available.length > VISIBLE && (
          <button
            type="button"
            onClick={() => setExpanded((value) => !value)}
            aria-expanded={expanded}
            className="-my-2 rounded-full px-2 py-2 text-sm font-bold text-primary outline-none hover:underline focus-visible:ring-[3px] focus-visible:ring-ring/50"
          >
            {expanded ? 'Ver menos' : `Ver todas (${available.length})`}
          </button>
        )}
      </div>
      <ul className="grid grid-cols-4 gap-1.5 lg:grid-cols-8">
        {visible.map((r) => (
          <li key={recentKey(r.productId, r.name)} className="vt-tile min-w-0" style={{ viewTransitionName: tileTransitionName(r.productId, r.name) } as CSSProperties}>
            <button
              type="button"
              aria-label={`Apuntar ${r.name}`}
              onClick={() => onAdd(r.productId !== null ? { productId: r.productId } : { customName: r.name })}
              // h-full: las fichas de una fila se estiran hasta la más alta (un nombre de tres líneas)
              className="relative flex h-full w-full flex-col items-center gap-1 rounded-lg border px-1 pt-2 pb-1.5 text-center outline-none transition-[background-color,border-color,transform] duration-150 hover:border-primary hover:bg-secondary focus-visible:ring-[3px] focus-visible:ring-ring/50 active:scale-96"
            >
              <Plus className="absolute top-1 right-1 size-3.5 text-primary" strokeWidth={3.5} aria-hidden="true" />
              <img src={productDrawing(r.name, r.categoryName)} alt="" decoding="async" draggable={false} className="size-9 shrink-0" />
              {/* El nombre siempre entero: hyphens parte por sílabas las palabras que no caben */}
              <span className="w-full text-xs leading-tight font-semibold hyphens-auto break-words">{r.name}</span>
            </button>
          </li>
        ))}
      </ul>
    </section>
  )
}
