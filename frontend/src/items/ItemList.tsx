import { Ellipsis, X } from 'lucide-react'
import { useState, type CSSProperties } from 'react'
import type { Item } from '@/api/types'
import { ProductDrawing } from '@/components/ProductDrawing'
import { tileTransitionName } from '@/lib/viewTransition'
import { groupBySection } from './groupBySection'
import { ItemDialog } from './ItemDialog'
import { morphClose, morphOpen, morphRemove } from './itemMorph'

type Props = {
  /** Solo lo pendiente, ya ordenado (por sección del súper y luego alfabético) */
  items: Item[]
  /** El círculo: ya lo tienes, fuera de la lista */
  onTake: (item: Item) => void
  onQuantity: (item: Item, quantity: number) => void
  onNote: (item: Item, note: string) => void
}

const HINT_KEY = 'hint-rows-seen'

function hintSeen(): boolean {
  try {
    return localStorage.getItem(HINT_KEY) === '1'
  } catch {
    return false // sin almacenamiento (modo privado…): se enseña la pista, no pasa nada
  }
}

/**
 * Lo que falta, en filas agrupadas por sección y en el orden de los pasillos: en el súper se lee de
 * arriba abajo, de una pasada. Cada fila tiene dos partes que se tocan:
 * - la fila (círculo, dibujo, nombre): "ya lo tengo", el producto sale de la lista (con «Deshacer»).
 *   Es lo que se hace en el súper, así que es lo más grande y fácil de acertar;
 * - «···», a la derecha: abre la cantidad y la nota en un modal que nace de la fila
 *   (items/ItemDialog). Solo ahí, para no abrirlo sin querer.
 * Sin carrito ni tachado: la lista es SOLO lo que falta.
 */
export function ItemList({ items, onTake, onQuantity, onNote }: Props) {
  // Se guarda el id (no el objeto): si otro miembro lo cambia en tiempo real, el panel muestra
  // siempre la versión actual, y si lo quita, el panel se cierra solo
  const [editingId, setEditingId] = useState<string | null>(null)
  const editing = items.find((item) => item.id === editingId) ?? null
  // Si el producto abierto sale de la lista (desde el modal o porque otro lo quita), se cierra
  if (editingId !== null && !editing) setEditingId(null)
  const [showHint, setShowHint] = useState(() => !hintSeen())

  const hideHint = () => {
    setShowHint(false)
    try {
      localStorage.setItem(HINT_KEY, '1')
    } catch {
      // sin almacenamiento: la pista volverá a salir la próxima vez
    }
  }

  // Quien ya ha quitado algo ya sabe cómo va: la pista sobra
  const take = (item: Item) => {
    if (showHint) hideHint()
    onTake(item)
  }

  if (items.length === 0) {
    return (
      <p className="rounded-lg bg-muted px-4 py-5 text-muted-foreground">
        No falta nada. Escribe abajo lo que necesites, o tócalo en «Utilizado recientemente».
      </p>
    )
  }

  return (
    <>
      {showHint && <RowHint onDismiss={hideHint} />}
      <div className="flex flex-col gap-5">
        {groupBySection(items).map((group) => (
          <section key={group.name} aria-label={`${group.name}: ${group.items.length}`}>
            <h3 className="flex items-baseline gap-2 text-sm font-bold" aria-hidden="true">
              {group.name}
              <span className="font-normal text-muted-foreground tabular-nums">{group.items.length}</span>
            </h3>
            <ul className="divide-y">
              {group.items.map((item) => (
                <ItemRow key={item.id} item={item} onTake={() => take(item)} onEdit={() => morphOpen(item.id, () => setEditingId(item.id))} />
              ))}
            </ul>
          </section>
        ))}
      </div>

      {editing && (
        <ItemDialog
          // key: al abrir otro producto, el formulario de la nota empieza de cero
          key={editing.id}
          item={editing}
          onClose={() => morphClose(editing.id, () => setEditingId(null))}
          onQuantity={onQuantity}
          onNote={onNote}
          // El modal vuelve a su fila y luego, ya a la vista, la fila sale de la lista
          onRemove={(item) => morphRemove(item.id, () => setEditingId(null), () => take(item))}
        />
      )}
    </>
  )
}

/**
 * Una fila de lo que falta. Toda la fila quita el producto: al pasar el ratón o al pulsar en
 * cualquier punto se marca el círculo, así se ve qué va a pasar. viewTransitionName: el mismo que su ficha en «Utilizado recientemente», así al
 * apuntarlo de ahí la ficha viaja hasta aquí, y al quitar uno las filas de debajo suben.
 */
function ItemRow({ item, onTake, onEdit }: { item: Item; onTake: () => void; onEdit: () => void }) {
  const described = `${item.name}${item.quantity > 1 ? `, ${item.quantity} unidades` : ''}${item.note ? `, ${item.note}` : ''}`
  return (
    <li data-item-row={item.id} className="vt-tile flex items-center" style={{ viewTransitionName: tileTransitionName(item.productId, item.name) } as CSSProperties}>
      {/* data-morph: las piezas que viajan al modal al tocar «···» (items/itemMorph.ts) */}
      <button
        type="button"
        onClick={onTake}
        aria-label={`Ya tengo ${described}: quitar de la lista`}
        className="group -ml-2.5 flex min-h-15 min-w-0 flex-1 items-center gap-1 rounded-lg py-2 text-left outline-none focus-visible:ring-[3px] focus-visible:ring-ring/50 focus-visible:ring-inset"
      >
        <span className="grid size-11 shrink-0 place-items-center">
          <span className="size-6 rounded-full border-2 border-input transition-colors duration-150 group-hover:border-primary group-hover:bg-secondary group-active:border-primary group-active:bg-primary" />
        </span>
        <span className="flex min-w-0 flex-1 items-center gap-3">
          <span data-morph="drawing" className="shrink-0">
            <ProductDrawing name={item.name} categoryName={item.categoryName} quantity={item.quantity} />
          </span>
          <span className="flex min-w-0 flex-1 flex-col">
            <span data-morph="name" className="w-fit max-w-full font-semibold break-words">
              {item.name}
            </span>
            {item.note && <span className="text-sm break-words text-muted-foreground">{item.note}</span>}
          </span>
        </span>
      </button>
      {/* Aparte y con 44 px: lo único que abre la cantidad y la nota */}
      <button
        type="button"
        onClick={onEdit}
        aria-label={`Cambiar cantidad o nota de ${item.name}`}
        className="-mr-2 grid size-11 shrink-0 place-items-center rounded-full text-muted-foreground outline-none transition-colors duration-150 hover:bg-accent hover:text-foreground focus-visible:ring-[3px] focus-visible:ring-ring/50"
      >
        <Ellipsis className="size-5" aria-hidden="true" />
      </button>
    </li>
  )
}

/** Pista para quien la usa por primera vez. */
function RowHint({ onDismiss }: { onDismiss: () => void }) {
  return (
    <div role="note" className="mb-4 flex items-start gap-3 rounded-lg bg-muted py-3 pr-2 pl-4 text-sm">
      <p className="flex-1 pt-0.5">
        Cuando lo tengas, tócalo y sale de la lista. Para cambiar la cantidad o añadir una nota, toca «···».
      </p>
      <button
        type="button"
        onClick={onDismiss}
        aria-label="Cerrar la pista"
        className="-my-1 grid size-9 shrink-0 place-items-center rounded-full outline-none transition-colors duration-150 hover:bg-background/70 focus-visible:ring-[3px] focus-visible:ring-ring/60"
      >
        <X className="size-4" aria-hidden="true" />
      </button>
    </div>
  )
}
