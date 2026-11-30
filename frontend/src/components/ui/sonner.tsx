import { CircleAlert, CircleCheck, Info, LoaderCircle } from 'lucide-react'
import type { CSSProperties } from 'react'
import { Toaster as Sonner, type ToasterProps } from 'sonner'

/**
 * Avisos tipo "toast" (sonner): una franja de tinta con letra blanca, que destaca sobre la app
 * blanca, y la acción ("Deshacer") en limón. Arriba en el centro: abajo están el buscador y la
 * barra de navegación. Los iconos van en blanco: en tinta, el aceituna o el tomate no se verían.
 */
export function Toaster(props: ToasterProps) {
  return (
    <Sonner
      theme="dark"
      position="top-center"
      offset={{ top: 'max(0.75rem, env(safe-area-inset-top))' }}
      mobileOffset={{ top: 'max(0.75rem, env(safe-area-inset-top))' }}
      icons={{
        success: <CircleCheck className="size-4" />,
        error: <CircleAlert className="size-4" />,
        info: <Info className="size-4" />,
        loading: <LoaderCircle className="size-4 animate-spin" />,
      }}
      style={
        {
          '--normal-bg': 'var(--foreground)',
          '--normal-text': 'var(--background)',
          '--normal-border': 'var(--foreground)',
          '--border-radius': 'var(--radius)',
        } as CSSProperties
      }
      toastOptions={{
        classNames: {
          toast: 'font-sans !rounded-lg !shadow-float',
          description: '!text-background/80',
          actionButton: '!bg-highlight !text-highlight-foreground !font-bold !rounded-full !px-3',
        },
      }}
      {...props}
    />
  )
}
