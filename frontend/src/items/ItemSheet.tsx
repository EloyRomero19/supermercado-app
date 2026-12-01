import { Minus, Plus } from 'lucide-react'
import { useId, useState } from 'react'
import type { Item } from '@/api/types'
import { BottomSheet } from '@/components/BottomSheet'
import { ProductDrawing } from '@/components/ProductDrawing'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

type Props = {
  item: Item
  open: boolean
  onClose: () => void
  onQuantity: (item: Item, quantity: number) => void
  onNote: (item: Item, note: string) => void
}

/**
 * La cantidad y la nota de un producto, en la hoja que sube desde abajo al tocar «···».
 * - La cantidad se guarda en cada toque de − o +.
 * - La nota se guarda al cerrar, se cierre como se cierre («Listo», Intro, tocar fuera, arrastrar
 *   hacia abajo o la X): nadie espera perder lo que ha escrito por cerrar de otra forma.
 * Para quitar el producto no hace falta: se toca su fila.
 */
export function ItemSheet({ item, open, onClose, onQuantity, onNote }: Props) {
  const [note, setNote] = useState(item.note ?? '')
  const ids = useId()

  const close = () => {
    if (note.trim() !== (item.note ?? '').trim()) onNote(item, note)
    onClose()
  }

  return (
    <BottomSheet
      open={open}
      onClose={close}
      title={item.name}
      description="Cantidad y nota"
      header={
        <div className="flex items-center gap-4">
          <ProductDrawing name={item.name} categoryName={item.categoryName} size="lg" />
          <div className="flex min-w-0 flex-col">
            <p className="text-lg leading-tight font-bold break-words">{item.name}</p>
            <p className="mt-0.5 text-sm text-muted-foreground">{item.categoryName ?? 'Escrito a mano'}</p>
            {item.addedByName && (
              <p className="text-sm">
                <span className="text-muted-foreground">Lo apuntó </span>
                <span className="font-semibold">{item.addedByName}</span>
              </p>
            )}
          </div>
        </div>
      }
    >
      <div className="flex items-center justify-between gap-4 border-y py-3">
        <span className="font-semibold" id={`${ids}-quantity`}>
          Cantidad
        </span>
        <div className="flex items-center gap-1" role="group" aria-labelledby={`${ids}-quantity`}>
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
        className="flex flex-col gap-4"
        onSubmit={(e) => {
          e.preventDefault()
          close()
        }}
      >
        <div className="flex flex-col gap-2">
          <label htmlFor={`${ids}-note`} className="font-semibold">
            Nota
          </label>
          {/* text-base (17 px): con menos, el iPhone amplía la página al escribir */}
          <Input
            id={`${ids}-note`}
            className="h-12 text-base"
            placeholder="Marca, tamaño, sin lactosa…"
            maxLength={200}
            enterKeyHint="done"
            value={note}
            onChange={(e) => setNote(e.target.value)}
          />
        </div>
        <Button type="submit" size="lg" className="h-12 text-base">
          Listo
        </Button>
      </form>
    </BottomSheet>
  )
}
