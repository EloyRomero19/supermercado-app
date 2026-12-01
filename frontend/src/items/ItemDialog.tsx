import { Minus, Plus, X } from 'lucide-react'
import { Dialog as DialogPrimitive } from 'radix-ui'
import { useEffect, useState } from 'react'
import type { Item } from '@/api/types'
import { ProductDrawing } from '@/components/ProductDrawing'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

type Props = {
  item: Item
  /** false: se cierra (con su fundido; el producto se sigue viendo mientras) */
  open: boolean
  onClose: () => void
  onQuantity: (item: Item, quantity: number) => void
  onNote: (item: Item, note: string) => void
}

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
 * La cantidad y la nota de un producto de la lista, en un modal en el centro (se abre con «···»).
 * Para quitar el producto no hace falta: se toca su fila. Radix, como en los demás modales, se
 * encarga del foco, Escape, tocar fuera para cerrar y bloquear el scroll de detrás; aparece y se va
 * con el mismo fundido corto que los demás modales. Su velo es el degradado bg-scrim (index.css):
 * no oscurece arriba, para que en la app instalada no haya corte con la barra de estado del móvil.
 */
export function ItemDialog({ item, open, onClose, onQuantity, onNote }: Props) {
  const [note, setNote] = useState(item.note ?? '')
  const area = useVisibleArea()

  return (
    <DialogPrimitive.Root open={open} onOpenChange={(value) => !value && onClose()}>
      <DialogPrimitive.Portal>
        <DialogPrimitive.Overlay className="fixed inset-0 z-50 bg-scrim duration-150 data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=open]:animate-in data-[state=open]:fade-in-0" />
        {/* Centra el panel en lo visible; deja pasar los toques al fondo (tocar fuera cierra) */}
        <div className="pointer-events-none fixed inset-x-0 z-50 grid place-items-center p-4 lg:left-(--rail-width)" style={{ top: area.top, height: area.height }}>
          <DialogPrimitive.Content
            className="pointer-events-auto relative flex max-h-full w-full max-w-sm flex-col overflow-y-auto overscroll-contain rounded-2xl bg-card shadow-float outline-none duration-150 data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=closed]:zoom-out-95 data-[state=open]:animate-in data-[state=open]:fade-in-0 data-[state=open]:zoom-in-95"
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

            {/* Arriba, como en la fila: el dibujo y al lado el nombre */}
            <div className="flex items-center gap-4 p-5 pr-14">
              <ProductDrawing name={item.name} categoryName={item.categoryName} size="lg" />
              <div className="flex min-w-0 flex-col gap-0.5">
                <DialogPrimitive.Title className="text-lg leading-tight font-bold break-words">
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

            <div className="flex flex-col gap-4 px-5 pb-5">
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

            </div>
          </DialogPrimitive.Content>
        </div>
      </DialogPrimitive.Portal>
    </DialogPrimitive.Root>
  )
}
