import { Minus, Plus, Trash2, X } from 'lucide-react'
import { Dialog as DialogPrimitive } from 'radix-ui'
import { useEffect, useState, type CSSProperties } from 'react'
import type { Item } from '@/api/types'
import { ProductDrawing } from '@/components/ProductDrawing'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { canAnimateTransitions } from '@/lib/viewTransition'
import { cn } from '@/lib/utils'

type Props = {
  item: Item
  onClose: () => void
  onQuantity: (item: Item, quantity: number) => void
  onNote: (item: Item, note: string) => void
  onRemove: (item: Item) => void
}

/** Nombres de las piezas que viajan desde la fila (ver items/itemMorph.ts e index.css) */
const morph = (name: string) => ({ viewTransitionName: name }) as CSSProperties

/**
 * La parte de la pantalla que se ve de verdad. En el iPhone el teclado no encoge la página, la
 * tapa: centrando en este hueco (y no en toda la pantalla) el modal sube cuando sale el teclado y
 * el campo de la nota no queda debajo. En Android (interactive-widget) coincide con la pantalla.
 */
function useVisibleArea() {
  const read = () => {
    const viewport = window.visualViewport
    return viewport ? { top: viewport.offsetTop, height: viewport.height } : { top: 0, height: window.innerHeight }
  }
  const [area, setArea] = useState(read)
  useEffect(() => {
    const viewport = window.visualViewport
    if (!viewport) return
    const update = () => setArea(read())
    viewport.addEventListener('resize', update)
    viewport.addEventListener('scroll', update)
    return () => {
      viewport.removeEventListener('resize', update)
      viewport.removeEventListener('scroll', update)
    }
  }, [])
  return area
}

/**
 * Lo que se puede cambiar de un producto de la lista, en un modal en el centro. Se abre desde
 * «···» y NACE DE SU FILA: la fila crece hasta ser el panel, el dibujo y el nombre vuelan a su
 * sitio y el resto sube después (items/itemMorph.ts). Radix (como en los demás modales) se encarga
 * del foco, Escape, tocar fuera para cerrar y bloquear el scroll de detrás.
 * Sin View Transitions o con "reducir movimiento" aparece con un zoom corto (o sin más).
 */
export function ItemDialog({ item, onClose, onQuantity, onNote, onRemove }: Props) {
  const [note, setNote] = useState(item.note ?? '')
  const area = useVisibleArea()
  // Si la fila hace la animación, el CSS del modal no debe hacer otra encima
  const [morphs] = useState(canAnimateTransitions)

  return (
    <DialogPrimitive.Root open onOpenChange={(open) => !open && onClose()}>
      <DialogPrimitive.Portal>
        <DialogPrimitive.Overlay
          className={cn('fixed inset-0 z-50 bg-overlay', !morphs && 'animate-in fade-in-0 duration-200')}
          style={morph('item-overlay')}
        />
        {/* Centra el panel en lo visible; deja pasar los toques al fondo (tocar fuera cierra) */}
        <div className="pointer-events-none fixed inset-x-0 z-50 grid place-items-center p-4" style={{ top: area.top, height: area.height }}>
          <DialogPrimitive.Content
            data-item-dialog
            className={cn(
              'pointer-events-auto relative flex max-h-full w-full max-w-sm flex-col overflow-y-auto overscroll-contain rounded-2xl bg-card shadow-float outline-none',
              !morphs && 'animate-in fade-in-0 zoom-in-95 duration-200 ease-out',
            )}
            style={morph('item-sheet')}
            // Al abrir, el foco va al panel y no al campo de la nota: así no salta el teclado
            onOpenAutoFocus={(event) => {
              event.preventDefault()
              ;(event.currentTarget as HTMLElement).focus()
            }}
          >
            <DialogPrimitive.Close
              aria-label="Cerrar"
              className="absolute top-2 right-2 grid size-11 place-items-center rounded-full text-muted-foreground outline-none transition-colors duration-150 hover:bg-accent hover:text-foreground focus-visible:ring-[3px] focus-visible:ring-ring/50"
            >
              <X className="size-5" aria-hidden="true" />
            </DialogPrimitive.Close>

            {/* Arriba, como en la fila: el dibujo y al lado el nombre (las dos piezas que viajan) */}
            <div className="flex items-center gap-4 p-5 pr-14">
              <span className="shrink-0" style={morph('item-drawing')}>
                <ProductDrawing name={item.name} categoryName={item.categoryName} size="lg" />
              </span>
              <div className="flex min-w-0 flex-col gap-0.5">
                <DialogPrimitive.Title className="w-fit max-w-full text-lg leading-tight font-bold break-words" style={morph('item-name')}>
                  {item.name}
                </DialogPrimitive.Title>
                <DialogPrimitive.Description className="text-sm text-muted-foreground">
                  {item.categoryName ?? 'Escrito a mano'}
                </DialogPrimitive.Description>
                {item.addedByName && (
                  <p className="text-sm">
                    <span className="text-muted-foreground">Lo apuntó </span>
                    <span className="font-semibold">{item.addedByName}</span>
                  </p>
                )}
              </div>
            </div>

            {/* El resto llega después, subiendo (data-item-body en index.css). Solo al abrir: al
                cerrar va dentro del panel, para que se encoja con él y no se salga */}
            <div data-item-body className="flex flex-col gap-4 px-5 pb-5">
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
            </div>
          </DialogPrimitive.Content>
        </div>
      </DialogPrimitive.Portal>
    </DialogPrimitive.Root>
  )
}
