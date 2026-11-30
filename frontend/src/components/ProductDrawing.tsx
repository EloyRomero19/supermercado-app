import { cn } from '@/lib/utils'
import { productDrawing } from '@/products/drawings'

const SIZES = {
  xs: 'size-7 rounded-md p-0.5',
  sm: 'size-11 rounded-lg p-1',
  md: 'size-13 rounded-lg p-1.5',
  lg: 'size-18 rounded-xl p-2',
}

type Props = {
  name: string
  categoryName: string | null
  size?: keyof typeof SIZES
  /** Unidades: si son más de una, se ven en una esquina del dibujo */
  quantity?: number
  className?: string
}

/**
 * Dibujo del producto (public/dibujos, ver products/drawings.ts) sobre un cuadrado garbanzo: así
 * todos los productos tienen el mismo tamaño y la lista se lee en columna. Es decorativo (alt=""):
 * el nombre del producto ya está escrito al lado. La cantidad, en una insignia de tinta.
 */
export function ProductDrawing({ name, categoryName, size = 'sm', quantity = 1, className }: Props) {
  return (
    <span className={cn('relative grid shrink-0 place-items-center bg-muted', SIZES[size], className)} aria-hidden="true">
      <img src={productDrawing(name, categoryName)} alt="" decoding="async" draggable={false} className="size-full" />
      {quantity > 1 && (
        <span
          className="absolute -right-1.5 -bottom-1.5 grid h-5 min-w-5 place-items-center rounded-full bg-foreground px-1 text-xs leading-none font-bold text-background ring-2 ring-background tabular-nums"
        >
          {quantity}
        </span>
      )}
    </span>
  )
}
