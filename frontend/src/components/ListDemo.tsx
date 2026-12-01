import { useEffect, useState } from 'react'
import { cn } from '@/lib/utils'
import { prefersReducedMotion } from '@/lib/layoutAnimation'
import { ProductDrawing } from './ProductDrawing'

const DEMO_ITEMS = [
  { name: 'Pan de barra', category: 'Panadería y bollería', note: null },
  { name: 'Tomate', category: 'Frutas y verduras', note: 'Maduros, para ensalada' },
  { name: 'Leche entera', category: 'Lácteos y huevos', note: null },
]

/** Cuándo se coge el primero tras abrir la página: lo justo para que se vea la lista quieta. */
const TAKE_MS = 1400
/** Lo que se ve el círculo marcado antes de que la fila se vaya. */
const MARKED_MS = 350
/** Lo que tarda la fila en irse (igual que la transición de CSS de abajo). */
const LEAVE_MS = 220

type Phase = 'shown' | 'marked' | 'leaving' | 'gone'
const NEXT: Record<Exclude<Phase, 'gone'>, [Phase, number]> = {
  shown: ['marked', TAKE_MS],
  marked: ['leaving', MARKED_MS],
  leaving: ['gone', LEAVE_MS],
}

/**
 * Demostración de cómo funciona la app, en la pantalla de entrada: tres filas de lo que falta y,
 * una sola vez, alguien toca el círculo del pan y la fila se va. Explica la idea sin texto de más a
 * quien llega nuevo. Decorativa (aria-hidden): el texto de al lado ya lo cuenta.
 * Con "reducir movimiento" se ve directamente el resultado.
 */
export function ListDemo({ className }: { className?: string }) {
  const [phase, setPhase] = useState<Phase>(() => (prefersReducedMotion() ? 'gone' : 'shown'))

  useEffect(() => {
    if (phase === 'gone') return
    const [next, delay] = NEXT[phase]
    const timer = window.setTimeout(() => setPhase(next), delay)
    return () => window.clearTimeout(timer)
  }, [phase])

  const items = phase === 'gone' ? DEMO_ITEMS.slice(1) : DEMO_ITEMS

  return (
    <div className={cn('rounded-2xl border px-4 pt-3 pb-1', className)} aria-hidden="true">
      <div className="flex items-baseline justify-between">
        <p className="text-lg font-extrabold tabular-nums">Faltan {phase === 'gone' ? 2 : 3}</p>
        <span className="flex items-center gap-1.5 text-xs text-muted-foreground">
          <span className="size-2 rounded-full bg-success" />
          En directo
        </span>
      </div>
      <ul className="divide-y">
        {items.map((item, index) => {
          const first = index === 0 && phase !== 'gone'
          return (
            <li
              key={item.name}
              className={cn('flex items-center gap-3 py-2 transition-[opacity,transform] duration-200', first && phase === 'leaving' && '-translate-x-4 opacity-0')}
            >
              <span
                className={cn(
                  'size-6 shrink-0 rounded-full border-2 border-input transition-colors duration-150',
                  first && phase !== 'shown' && 'border-primary bg-primary',
                )}
              />
              <ProductDrawing name={item.name} categoryName={item.category} size="sm" />
              <span className="flex min-w-0 flex-col">
                <span className="font-semibold">{item.name}</span>
                {item.note && <span className="text-sm text-muted-foreground">{item.note}</span>}
              </span>
            </li>
          )
        })}
      </ul>
    </div>
  )
}
