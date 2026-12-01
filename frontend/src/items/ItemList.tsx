import { Ellipsis, X } from 'lucide-react'
import { memo, useCallback, useLayoutEffect, useRef, useState } from 'react'
import type { Item } from '@/api/types'
import { ProductDrawing } from '@/components/ProductDrawing'
import { prefersReducedMotion } from '@/lib/layoutAnimation'
import { cn } from '@/lib/utils'
import { groupBySection } from './groupBySection'
import { ItemSheet } from './ItemSheet'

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
 * - «···», a la derecha: abre la cantidad y la nota en la hoja que sube desde abajo
 *   (items/ItemSheet). Solo ahí, para no abrirla sin querer.
 * Sin carrito ni tachado: la lista es SOLO lo que falta.
 */
export function ItemList({ items, onTake, onQuantity, onNote }: Props) {
  // El producto abierto en la hoja. Se guarda el id (no el objeto): si otro miembro lo cambia en
  // tiempo real, la hoja enseña la versión actual, y si lo quita, la hoja se cierra
  const [editingId, setEditingId] = useState<string | null>(null)
  const editing = items.find((item) => item.id === editingId) ?? null
  if (editingId !== null && !editing) setEditingId(null)
  // El último abierto: la hoja lo sigue enseñando mientras baja al cerrarse
  const [shown, setShown] = useState<Item | null>(null)
  if (editing && editing !== shown) setShown(editing)
  // Cada apertura cuenta: la nota empieza de cero aunque se vuelva a abrir el mismo producto
  const [opens, setOpens] = useState(0)
  const edit = (item: Item) => {
    setOpens((n) => n + 1)
    setEditingId(item.id)
  }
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

  // Siempre las mismas funciones para las filas (memo), que llaman a la versión actual de take/edit
  const latest = useRef({ take, edit })
  useLayoutEffect(() => {
    latest.current = { take, edit }
  })
  const onRowTake = useCallback((item: Item) => latest.current.take(item), [])
  const onRowEdit = useCallback((item: Item) => latest.current.edit(item), [])

  if (items.length === 0) {
    return (
      <p data-flip="empty" className="rounded-lg bg-muted px-4 py-5 text-muted-foreground">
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
            <h3 data-flip={`section:${group.name}`} className="flex items-baseline gap-2 text-sm font-bold" aria-hidden="true">
              {group.name}
              <span className="font-normal text-muted-foreground tabular-nums">{group.items.length}</span>
            </h3>
            <ul className="divide-y">
              {group.items.map((item) => (
                <ItemRow key={item.id} item={item} onTake={onRowTake} onEdit={onRowEdit} />
              ))}
            </ul>
          </section>
        ))}
      </div>

      {shown && (
        <ItemSheet
          key={`${shown.id}:${opens}`}
          item={shown}
          open={editing !== null}
          onClose={() => setEditingId(null)}
          onQuantity={onQuantity}
          onNote={onNote}
        />
      )}
    </>
  )
}

/**
 * Una fila de lo que falta. Toda la fila quita el producto: al pasar el ratón o al pulsar en
 * cualquier punto se marca el círculo, así se ve qué va a pasar. Al tocarla, el círculo se rellena
 * con su marca y, un instante después, la fila se va (su dibujo sube a «Faltan N»).
 * data-flip / data-drawing: las piezas que anima lib/layoutAnimation; "isolate": la franja de
 * limón de lo recién apuntado va detrás del contenido.
 */
type RowProps = { item: Item; onTake: (item: Item) => void; onEdit: (item: Item) => void }

// memo: al quitar, apuntar o abrir la hoja solo se vuelve a pintar la fila que cambia, no todas (con
// listas largas se nota en el móvil). Funciona porque onTake/onEdit no cambian y cada producto
// conserva su objeto mientras no se modifica.
const ItemRow = memo(function ItemRow({ item, onTake, onEdit }: RowProps) {
  const [checked, setChecked] = useState(false)
  const described = `${item.name}${item.quantity > 1 ? `, ${item.quantity} unidades` : ''}${item.note ? `, ${item.note}` : ''}`
  const take = () => {
    if (checked) return
    if (prefersReducedMotion()) {
      onTake(item)
      return
    }
    setChecked(true)
    // El tiempo justo para ver la marca dibujarse antes de que la fila se vaya: corto, para poder
    // quitar varias seguidas sin esperar
    setTimeout(() => onTake(item), 120)
  }
  return (
    <li data-flip={`row:${item.id}`} className="relative isolate flex items-center">
      <button
        type="button"
        onClick={take}
        aria-label={`Ya tengo ${described}: quitar de la lista`}
        className="group -ml-2.5 flex min-h-15 min-w-0 flex-1 items-center gap-1 rounded-lg py-2 text-left outline-none focus-visible:ring-[3px] focus-visible:ring-ring/50 focus-visible:ring-inset"
      >
        <span className="grid size-11 shrink-0 place-items-center">
          <span
            className={cn(
              'grid size-6 place-items-center rounded-full border-2 border-input transition-colors duration-150 group-hover:border-primary group-hover:bg-secondary group-active:border-primary group-active:bg-primary',
              checked && 'border-primary bg-primary group-hover:bg-primary',
            )}
          >
            <svg
              viewBox="0 0 24 24"
              aria-hidden="true"
              className={cn(
                'size-4 fill-none stroke-primary-foreground stroke-3 [stroke-dasharray:20] [stroke-linecap:round] [stroke-linejoin:round] transition-[stroke-dashoffset] duration-100 ease-out',
                checked ? '[stroke-dashoffset:0]' : '[stroke-dashoffset:20]',
              )}
            >
              <path d="M6 12.5l4 4 8-9" />
            </svg>
          </span>
        </span>
        <span className="flex min-w-0 flex-1 items-center gap-3">
          <span data-drawing className="shrink-0">
            <ProductDrawing name={item.name} categoryName={item.categoryName} quantity={item.quantity} />
          </span>
          <span className="flex min-w-0 flex-1 flex-col">
            <span className="font-semibold break-words">{item.name}</span>
            {item.note && <span className="text-sm break-words text-muted-foreground">{item.note}</span>}
          </span>
        </span>
      </button>
      {/* Aparte y con 44 px: lo único que abre la cantidad y la nota */}
      <button
        type="button"
        onClick={() => onEdit(item)}
        aria-label={`Cambiar cantidad o nota de ${item.name}`}
        className="-mr-2 grid size-11 shrink-0 place-items-center rounded-full text-muted-foreground outline-none transition-colors duration-150 hover:bg-accent hover:text-foreground focus-visible:ring-[3px] focus-visible:ring-ring/50"
      >
        <Ellipsis className="size-5" aria-hidden="true" />
      </button>
    </li>
  )
})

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
