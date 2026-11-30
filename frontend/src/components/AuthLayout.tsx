import type { ReactNode } from 'react'
import { Link } from 'react-router'
import { BrandMark } from './BrandMark'
import { ListDemo } from './ListDemo'

type Props = { title: string; subtitle: string; children: ReactNode; footer: ReactNode }

/**
 * Pantallas sin sesión (login y registro). Quien llega nuevo tiene que entender qué es esto antes
 * de dar su email: arriba (a la izquierda en escritorio) qué hace la app, con una lista de
 * ejemplo en la que alguien coge el pan y su fila desaparece; después, el formulario.
 */
export function AuthLayout({ title, subtitle, children, footer }: Props) {
  return (
    <div className="flex min-h-dvh flex-col pb-safe lg:grid lg:grid-cols-2">
      <section className="px-5 pt-safe pb-8 lg:flex lg:flex-col lg:border-r lg:bg-muted lg:px-12 lg:pb-12 xl:px-20" aria-labelledby="app-pitch">
        <div className="flex h-14 items-center gap-2.5 text-lg font-extrabold lg:h-20">
          <BrandMark className="size-9" />
          ¿Qué falta?
        </div>
        <div className="mx-auto w-full max-w-md lg:my-auto">
          <h1 id="app-pitch" className="mt-4 text-2xl leading-[1.1] font-extrabold tracking-tight text-balance lg:text-4xl">
            La lista de la compra de casa, compartida.
          </h1>
          <p className="mt-3 max-w-[38ch] text-pretty text-muted-foreground lg:text-lg">
            Apuntas lo que se acaba. Quien va al súper lo ve al momento y lo quita al cogerlo.
          </p>
          <ListDemo className="mt-6 bg-background" />
        </div>
      </section>

      <main className="mx-auto flex w-full max-w-md flex-1 flex-col gap-5 px-5 pt-4 pb-8 lg:justify-center lg:pt-12">
        <div>
          <h2 className="text-2xl font-extrabold tracking-tight">{title}</h2>
          <p className="mt-1 text-muted-foreground">{subtitle}</p>
        </div>

        {children}

        <p className="text-muted-foreground">{footer}</p>
        <p className="mt-auto pt-6 text-sm lg:mt-0">
          <Link to="/privacidad" className="text-muted-foreground underline underline-offset-4 hover:text-foreground">
            Privacidad
          </Link>
        </p>
      </main>
    </div>
  )
}
