import { Ellipsis, Minus, Plus, Trash2, X } from 'lucide-react'
import { useState, type CSSProperties } from 'react'
import type { Item } from '@/api/types'
import { BottomSheet } from '@/components/BottomSheet'
import { ProductDrawing } from '@/components/ProductDrawing'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { tileTransitionName } from '@/lib/viewTransition'
import { groupBySection } from './groupBySection'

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
 * - el círculo de la izquierda: "ya lo tengo", el producto sale de la lista (con «Deshacer»);
 * - el resto (dibujo, nombre, «···»): abre la cantidad y la nota.
 * Sin carrito ni tachado: la lista es SOLO lo que falta.
 */
export function ItemList({ items, onTake, onQuantity, onNote }: Props) {
  // Se guarda el id (no el objeto): si otro miembro lo cambia en tiempo real, el panel muestra
  // siempre la versión actual, y si lo quita, el panel se cierra solo
  const [editingId, setEditingId] = useState<string | null>(null)
  const editing = items.find((item) => item.id === editingId) ?? null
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
                <ItemRow key={item.id} item={item} onTake={() => take(item)} onEdit={() => setEditingId(item.id)} />
              ))}
            </ul>
          </section>
        ))}
      </div>

      {editing && (
        <ItemSheet
          // key: al abrir otro producto, el formulario de la nota empieza de cero
          key={editing.id}
          item={editing}
          onClose={() => setEditingId(null)}
          onQuantity={onQuantity}
          onNote={onNote}
          onRemove={(item) => {
            setEditingId(null)
            take(item)
          }}
        />
      )}
    </>
  )
}

/**
 * Una fila de lo que falta. viewTransitionName: el mismo que su ficha en «Utilizado recientemente», así al
 * apuntarlo de ahí la ficha viaja hasta aquí, y al quitar uno las filas de debajo suben.
 */
function ItemRow({ item, onTake, onEdit }: { item: Item; onTake: () => void; onEdit: () => void }) {
  const described = `${item.name}${item.quantity > 1 ? `, ${item.quantity} unidades` : ''}${item.note ? `, ${item.note}` : ''}`
  return (
    <li className="flex items-center" style={{ viewTransitionName: tileTransitionName(item.productId, item.name) } as CSSProperties}>
      {/* El círculo ocupa poco a la vista pero el botón mide 44 px: fácil de acertar con el pulgar */}
      <button
        type="button"
        onClick={onTake}
        aria-label={`Ya tengo ${described}: quitar de la lista`}
        className="group -ml-2.5 grid size-11 shrink-0 place-items-center rounded-full outline-none focus-visible:ring-[3px] focus-visible:ring-ring/50"
      >
        <span className="size-6 rounded-full border-2 border-input transition-colors duration-150 group-hover:border-primary group-hover:bg-secondary group-active:border-primary group-active:bg-primary" />
      </button>
      <button
        type="button"
        onClick={onEdit}
        aria-label={`${described}. Cambiar cantidad o nota`}
        className="flex min-h-15 min-w-0 flex-1 items-center gap-3 rounded-lg py-2 pl-1 text-left outline-none transition-colors duration-150 hover:bg-accent focus-visible:ring-[3px] focus-visible:ring-ring/50 focus-visible:ring-inset"
      >
        <ProductDrawing name={item.name} categoryName={item.categoryName} quantity={item.quantity} />
        <span className="flex min-w-0 flex-1 flex-col">
          <span className="font-semibold break-words">{item.name}</span>
          {item.note && <span className="text-sm break-words text-muted-foreground">{item.note}</span>}
        </span>
        <Ellipsis className="mr-1 size-5 shrink-0 text-muted-foreground" aria-hidden="true" />
      </button>
    </li>
  )
}

/** Pista para quien la usa por primera vez. */
function RowHint({ onDismiss }: { onDismiss: () => void }) {
  return (
    <div role="note" className="mb-4 flex items-start gap-3 rounded-lg bg-muted py-3 pr-2 pl-4 text-sm">
      <p className="flex-1 pt-0.5">
        Cuando lo tengas, toca el círculo y sale de la lista. Toca el producto para cambiar la cantidad o añadir una nota.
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

type SheetProps = {
  item: Item
  onClose: () => void
  onQuantity: (item: Item, quantity: number) => void
  onNote: (item: Item, note: string) => void
  onRemove: (item: Item) => void
}

/** Lo que se puede cambiar de un producto de la lista. */
function ItemSheet({ item, onClose, onQuantity, onNote, onRemove }: SheetProps) {
  const [note, setNote] = useState(item.note ?? '')

  return (
    <BottomSheet open onClose={onClose} title={item.name} description={item.categoryName ?? 'Escrito a mano'}>
      <div className="flex items-center gap-4">
        <ProductDrawing name={item.name} categoryName={item.categoryName} size="lg" />
        {item.addedByName && (
          <p className="text-sm">
            <span className="text-muted-foreground">Lo apuntó </span>
            <span className="font-semibold">{item.addedByName}</span>
          </p>
        )}
      </div>

      <div className="flex items-center justify-between gap-4 border-y py-3">
        <span className="font-semibold" id="quantity-label">
          Cantidad
        </span>
        <div className="flex h-11 items-center gap-1" role="group" aria-labelledby="quantity-label">
          <Button
            variant="outline"
            size="icon"
            className="size-11 border-2 border-primary text-primary hover:text-primary"
            aria-label="Quitar uno"
            disabled={item.quantity <= 1}
            onClick={() => onQuantity(item, item.quantity - 1)}
          >
            <Minus aria-hidden="true" />
          </Button>
          <span key={item.quantity} className="min-w-10 animate-pop-in text-center text-lg font-bold tabular-nums" aria-live="polite">
            {item.quantity}
          </span>
          <Button
            variant="outline"
            size="icon"
            className="size-11 border-2 border-primary text-primary hover:text-primary"
            aria-label="Añadir uno más"
            onClick={() => onQuantity(item, item.quantity + 1)}
          >
            <Plus aria-hidden="true" />
          </Button>
        </div>
      </div>

      <form
        className="flex flex-col gap-2"
        onSubmit={(e) => {
          e.preventDefault()
          onNote(item, note)
          onClose()
        }}
      >
        <Label htmlFor="item-note">Nota</Label>
        <Input id="item-note" className="h-11" placeholder="Marca, tamaño, sin lactosa…" maxLength={200} value={note} onChange={(e) => setNote(e.target.value)} />
        <Button type="submit" size="lg" className="mt-1" disabled={note === (item.note ?? '')}>
          Guardar nota
        </Button>
      </form>

      <Button variant="ghost" size="lg" className="text-destructive hover:bg-destructive/10 hover:text-destructive" onClick={() => onRemove(item)}>
        <Trash2 aria-hidden="true" />
        Quitar de la lista
      </Button>
    </BottomSheet>
  )
}
