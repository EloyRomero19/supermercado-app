import { Link2, Plus } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Navigate } from 'react-router'
import { ApiError } from '@/api/client'
import { getMyLists } from '@/api/lists'
import type { ListSummary } from '@/api/types'
import { AppSkeleton } from '@/components/AppSkeleton'
import { BrandMark } from '@/components/BrandMark'
import { FormAlert } from '@/components/FormAlert'
import { PageHeader } from '@/components/PageHeader'
import { Button } from '@/components/ui/button'
import { JoinListDialog } from '@/lists/JoinListDialog'
import { lastListId } from '@/lists/lastList'
import { NewListDialog } from '@/lists/NewListDialog'
import { pickListToShop } from '@/lists/pickListToShop'
import { LIST_DRAWING_URL } from '@/products/drawings'

/**
 * Pestaña "Listas": abre directamente la lista que estás usando (la última que abriste o, si no,
 * la que tiene más por comprar). Las demás se cambian desde el título ("Mis listas ▾").
 * Solo si aún no tienes ninguna se queda aquí, para crear una o unirte.
 */
export function HomePage() {
  const [lists, setLists] = useState<ListSummary[] | null>(null)
  const [loadError, setLoadError] = useState<string | null>(null)
  const [dialog, setDialog] = useState<'new' | 'join' | null>(null)

  useEffect(() => {
    // "ignore" evita guardar una respuesta si el componente ya se desmontó (o en el doble efecto de StrictMode)
    let ignore = false
    getMyLists()
      .then((result) => !ignore && setLists(result))
      .catch((error: unknown) => !ignore && setLoadError(error instanceof ApiError ? error.message : 'Error al cargar tus listas'))
    return () => {
      ignore = true
    }
  }, [])

  const main = lists && pickListToShop(lists, lastListId())
  // replace: así "atrás" no vuelve a esta página de paso
  if (main) return <Navigate to={`/listas/${main.id}`} replace />
  if (!lists && !loadError) return <AppSkeleton label="Cargando tus listas" />

  return (
    <>
      <PageHeader title="Listas" leading={<BrandMark className="size-9 lg:hidden" />} />

      <main className="flex w-full max-w-3xl flex-col gap-4 px-4 pt-5 lg:px-8">
        <FormAlert message={loadError} />
        {lists && (
          <section aria-labelledby="no-lists-title" className="flex max-w-md flex-col gap-2">
            <div className="grid h-40 place-items-center rounded-xl bg-muted" aria-hidden="true">
              <img src={LIST_DRAWING_URL} alt="" className="size-24" />
            </div>
            <h2 id="no-lists-title" className="mt-3 text-lg font-bold">
              Aún no tienes ninguna lista
            </h2>
            <p className="text-muted-foreground">Crea una para tu casa o únete a la de alguien con el enlace que te haya enviado.</p>
            <div className="mt-3 grid gap-2 sm:grid-cols-2">
              <Button size="lg" onClick={() => setDialog('new')}>
                <Plus aria-hidden="true" />
                Crear una lista
              </Button>
              <Button size="lg" variant="outline" onClick={() => setDialog('join')}>
                <Link2 aria-hidden="true" />
                Unirse con un enlace
              </Button>
            </div>
          </section>
        )}
      </main>

      <NewListDialog open={dialog === 'new'} onOpenChange={(open) => setDialog(open ? 'new' : null)} />
      <JoinListDialog open={dialog === 'join'} onOpenChange={(open) => setDialog(open ? 'join' : null)} />
    </>
  )
}
