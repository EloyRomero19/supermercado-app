import { Check, Plus } from 'lucide-react'
import type { CSSProperties } from 'react'
import { ProductDrawing } from './ProductDrawing'

type Props = {
  name: string
  categoryName: string | null
  /** Ya está en la lista: a la derecha dice «Apuntado» en vez del «+» */
  pending: boolean
  /** Texto que dice qué pasa al tocarla ("Apuntar Pan") */
  label: string
  onClick: () => void
  /** Línea pequeña bajo el nombre ("Apuntar tal cual") */
  note?: string | null
  quantity?: number
  busy?: boolean
  /** Ver lib/viewTransition.ts: el producto "viaja" a su sitio en la lista al apuntarlo */
  transitionName?: string
}

/**
 * Un producto que se puede apuntar (el buscador, una sección): dibujo, nombre y, a la derecha, un
 * «+» aceituna o «Apuntado» si ya está en la lista. Toda la fila es el botón: un toque apunta o,
 * si ya estaba, lo quita (como en la lista).
 */
export function CatalogRow({ name, categoryName, pending, label, onClick, note, quantity, busy, transitionName }: Props) {
  return (
    <li style={transitionName ? ({ viewTransitionName: transitionName } as CSSProperties) : undefined}>
      <button
        type="button"
        aria-label={label}
        aria-busy={busy || undefined}
        disabled={busy}
        onClick={onClick}
        className="-mx-2 flex min-h-15 w-[calc(100%+1rem)] items-center gap-3 rounded-lg px-2 py-2 text-left outline-none transition-colors duration-150 hover:bg-accent focus-visible:ring-[3px] focus-visible:ring-ring/50 focus-visible:ring-inset disabled:opacity-60"
      >
        <ProductDrawing name={name} categoryName={categoryName} quantity={quantity} />
        <span className="flex min-w-0 flex-1 flex-col">
          <span className="font-semibold break-words">{name}</span>
          {note && <span className="text-sm text-muted-foreground">{note}</span>}
        </span>
        {pending ? (
          <span className="flex shrink-0 items-center gap-1 rounded-full bg-secondary px-2.5 py-1 text-xs font-bold text-secondary-foreground">
            <Check className="size-3.5" strokeWidth={3} aria-hidden="true" />
            Apuntado
          </span>
        ) : (
          <span className="grid size-8 shrink-0 place-items-center rounded-full border-2 border-primary text-primary" aria-hidden="true">
            <Plus className="size-4" strokeWidth={3} />
          </span>
        )}
      </button>
    </li>
  )
}
