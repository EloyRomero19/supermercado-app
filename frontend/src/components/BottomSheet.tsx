import { X } from 'lucide-react'
import { useEffect, useRef, useState, type PointerEvent, type ReactNode } from 'react'
import { Sheet, SheetClose, SheetContent, SheetDescription, SheetHeader, SheetTitle } from '@/components/ui/sheet'
import { cn } from '@/lib/utils'

type Props = {
  open: boolean
  onClose: () => void
  title: string
  description?: string
  /** Cabecera propia (p. ej. el dibujo y el nombre de un producto). El título sigue ahí para los
   *  lectores de pantalla. */
  header?: ReactNode
  children: ReactNode
  className?: string
}

/** Lo que hay que arrastrar hacia abajo para cerrar (en px), o la velocidad (px/ms) de un gesto rápido */
const CLOSE_DISTANCE = 90
const CLOSE_SPEED = 0.6

/**
 * Cuánto tapa el teclado por abajo. En el iPhone el teclado no encoge la página, se pone encima:
 * sin esto, el panel (pegado abajo) quedaría detrás. En Android (interactive-widget en index.html)
 * la página ya se encoge y esto vale 0.
 */
function useKeyboardInset(active: boolean) {
  const [inset, setInset] = useState(0)
  useEffect(() => {
    const viewport = window.visualViewport
    if (!active || !viewport) return
    const update = () => setInset(Math.max(0, Math.round(window.innerHeight - viewport.height - viewport.offsetTop)))
    update()
    viewport.addEventListener('resize', update)
    viewport.addEventListener('scroll', update)
    return () => {
      viewport.removeEventListener('resize', update)
      viewport.removeEventListener('scroll', update)
      setInset(0)
    }
  }, [active])
  return inset
}

/**
 * Panel que sube desde abajo (el Sheet de shadcn/ui, hecho con Radix), como los de las apps del
 * móvil. Radix se encarga del foco, la tecla Escape, el velo y de bloquear el scroll de detrás.
 * Además:
 * - Se cierra arrastrándolo hacia abajo desde el asa o la cabecera (o con un gesto rápido).
 * - Sube por encima del teclado del iPhone y respeta la zona de la barra de inicio.
 * - En escritorio no ocupa todo el ancho: va centrado sobre el contenido (a la derecha del menú).
 * - El velo es un degradado que no oscurece arriba (bg-scrim en index.css): sin corte con la barra
 *   de estado del móvil.
 */
export function BottomSheet({ open, onClose, title, description, header, children, className }: Props) {
  const contentRef = useRef<HTMLDivElement>(null)
  const drag = useRef<{ y: number; t: number; dy: number } | null>(null)
  // Cerrado arrastrando: el panel ya está fuera, así que no repite la animación de salida
  const [draggedOut, setDraggedOut] = useState(false)
  const keyboard = useKeyboardInset(open)

  // Al volver a abrirse, se olvida: se calcula al pintar (como MissingCount), sin un efecto
  const [wasOpen, setWasOpen] = useState(open)
  if (open !== wasOpen) {
    setWasOpen(open)
    if (open) setDraggedOut(false)
  }

  const onPointerDown = (event: PointerEvent<HTMLDivElement>) => {
    if (event.button !== 0 || (event.target as HTMLElement).closest('button, a, input, textarea')) return
    drag.current = { y: event.clientY, t: performance.now(), dy: 0 }
    event.currentTarget.setPointerCapture(event.pointerId)
  }
  const onPointerMove = (event: PointerEvent<HTMLDivElement>) => {
    const content = contentRef.current
    if (!drag.current || !content) return
    // Solo hacia abajo; hacia arriba se resiste un poco (como en el móvil)
    const raw = event.clientY - drag.current.y
    drag.current.dy = raw > 0 ? raw : raw / 6
    content.style.transition = 'none'
    content.style.transform = `translateY(${drag.current.dy}px)`
  }
  const onPointerUp = () => {
    const content = contentRef.current
    const state = drag.current
    drag.current = null
    if (!state || !content) return
    const speed = state.dy / Math.max(1, performance.now() - state.t)
    if (state.dy > CLOSE_DISTANCE || (state.dy > 20 && speed > CLOSE_SPEED)) {
      content.style.transition = 'transform 180ms ease-in'
      content.style.transform = 'translateY(100%)'
      setDraggedOut(true)
      setTimeout(onClose, 170)
    } else {
      content.style.transition = 'transform 220ms cubic-bezier(0.22, 1, 0.36, 1)'
      content.style.transform = ''
    }
  }

  return (
    <Sheet open={open} onOpenChange={(value) => !value && onClose()}>
      <SheetContent
        ref={contentRef}
        side="bottom"
        showCloseButton={false}
        style={{ bottom: keyboard, animation: draggedOut ? 'none' : undefined }}
        // El foco va al panel (que anuncia su título), no al primer botón: ni anillo de foco en la X
        // al abrir con el dedo, ni el teclado del móvil saltando por un campo
        onOpenAutoFocus={(event) => {
          event.preventDefault()
          contentRef.current?.focus()
        }}
        className={cn(
          'mx-auto max-h-[calc(100dvh-2rem)] w-full max-w-xl gap-0 overflow-y-auto overscroll-contain pb-safe outline-none focus-visible:outline-none lg:left-(--rail-width)',
          className,
        )}
      >
        {/* Asa y cabecera: de aquí se arrastra para cerrar (touch-none: el gesto es nuestro) */}
        <div className="touch-none select-none" onPointerDown={onPointerDown} onPointerMove={onPointerMove} onPointerUp={onPointerUp} onPointerCancel={onPointerUp}>
          <div className="mx-auto mt-2.5 h-1.5 w-10 shrink-0 rounded-full bg-border" aria-hidden="true" />
          <SheetHeader className="relative px-5 pt-3 pb-3 pr-14 text-left">
            <SheetTitle className={header ? 'sr-only' : 'text-lg font-bold'}>{title}</SheetTitle>
            {/* Radix pide descripción para lectores de pantalla; si no hay, se oculta visualmente */}
            <SheetDescription className={description && !header ? undefined : 'sr-only'}>{description ?? title}</SheetDescription>
            {header}
          </SheetHeader>
        </div>
        <SheetClose
          aria-label="Cerrar"
          className="absolute top-3 right-3 grid size-11 place-items-center rounded-full text-muted-foreground outline-none transition-colors duration-150 hover:bg-accent hover:text-foreground focus-visible:ring-[3px] focus-visible:ring-ring/50"
        >
          <X className="size-5" aria-hidden="true" />
        </SheetClose>
        <div className="flex flex-col gap-4 px-5 pb-6">{children}</div>
      </SheetContent>
    </Sheet>
  )
}
