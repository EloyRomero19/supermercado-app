import { CircleAlert, CircleCheck, Info, LoaderCircle } from 'lucide-react'
import type { CSSProperties } from 'react'
import { Toaster as Sonner, type ToasterProps } from 'sonner'

/**
 * Avisos tipo "toast" (sonner): un panel de tinta con letra blanca, que destaca sobre la app
 * blanca, y la acción ("Deshacer") en limón, a mano del pulgar. ABAJO, justo encima del buscador y
 * de la barra de pestañas (--toast-bottom en index.css): arriba, en la app instalada, bajaba por
 * detrás de la barra de estado del móvil y se veía como un fogonazo. Sube como los paneles (20 px
 * de radio). Los iconos van en blanco: en tinta, el aceituna o el tomate no se verían.
 */
export function Toaster(props: ToasterProps) {
  return (
    <Sonner
      theme="dark"
      position="bottom-center"
      offset={{ bottom: 'var(--toast-bottom)' }}
      mobileOffset={{ bottom: 'var(--toast-bottom)', left: '1rem', right: '1rem' }}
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
          '--border-radius': 'calc(var(--radius) + 10px)',
        } as CSSProperties
      }
      toastOptions={{
        classNames: {
          toast: 'font-sans !rounded-2xl !shadow-float',
          description: '!text-background/80',
          actionButton: '!bg-highlight !text-highlight-foreground !font-bold !rounded-full !px-3',
        },
      }}
      {...props}
    />
  )
}
