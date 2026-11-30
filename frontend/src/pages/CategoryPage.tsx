import { ArrowLeft, SearchX } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router'
import { toast } from 'sonner'
import { ApiError } from '@/api/client'
import { addItem, deleteItem, getItems } from '@/api/items'
import { getCategories, getCategoryProducts } from '@/api/products'
import type { Category, Item, Product } from '@/api/types'
import { AppSkeleton } from '@/components/AppSkeleton'
import { EmptyState } from '@/components/EmptyState'
import { CatalogRow } from '@/components/CatalogRow'
import { Button } from '@/components/ui/button'
import { errorMessage } from '@/items/itemFeedback'

type Loaded = { category: Category; products: Product[]; items: Item[] }

/**
 * Una sección del súper con TODOS sus productos de la A a la Z, en filas: «Apuntado» si ya está en
 * la lista (un toque lo quita), «+» si no (un toque lo añade). Para repasar la nevera o la despensa
 * sin acordarse del nombre exacto. Al volver, la lista se recarga (se vuelve a montar ListPage).
 */
export function CategoryPage() {
  const { listId = '', categoryId = '' } = useParams()
  const [loaded, setLoaded] = useState<Loaded | null>(null)
  const [error, setError] = useState<string | null>(null)
  // Productos con una petición en marcha: no se pueden volver a tocar hasta que responda
  const [busy, setBusy] = useState<ReadonlySet<number>>(new Set())

  // Se llega desde el final de la lista: sin esto, la página se abriría a la misma altura
  useEffect(() => {
    window.scrollTo(0, 0)
  }, [categoryId])

  useEffect(() => {
    let ignore = false
    const id = Number(categoryId)
    Promise.all([getCategories(), getCategoryProducts(id), getItems(listId)])
      .then(([categories, products, items]) => {
        if (ignore) return
        const category = categories.find((c) => c.id === id)
        if (!category) return setError('Esta sección no existe.')
        products.sort((a, b) => a.name.localeCompare(b.name, 'es'))
        setLoaded({ category, products, items })
      })
      .catch((e: unknown) => !ignore && setError(e instanceof ApiError && e.status === 404 ? 'Esta lista no existe o ya no tienes acceso a ella.' : errorMessage(e)))
    return () => {
      ignore = true
    }
  }, [listId, categoryId])

  const back = (
    <Button asChild variant="ghost" size="icon" className="-ml-2 size-11">
      <Link to={`/listas/${listId}`} aria-label="Volver a la lista">
        <ArrowLeft className="size-5" aria-hidden="true" />
      </Link>
    </Button>
  )

  if (error) {
    return (
      <main className="mx-auto w-full max-w-4xl p-4 lg:px-8">
        <EmptyState icon={<SearchX />} title="Sección no disponible" description={error} action={<Button asChild><Link to={`/listas/${listId}`}>Volver a la lista</Link></Button>} />
      </main>
    )
  }
  if (!loaded) return <AppSkeleton label="Cargando la sección" />

  const { category, products, items } = loaded
  const pendingOf = (productId: number) => items.find((item) => item.productId === productId)
  const inList = products.filter((product) => pendingOf(product.id)).length

  const setItems = (update: (items: Item[]) => Item[]) => setLoaded((prev) => prev && { ...prev, items: update(prev.items) })
  const setBusyFor = (productId: number, value: boolean) =>
    setBusy((current) => {
      const next = new Set(current)
      if (value) next.add(productId)
      else next.delete(productId)
      return next
    })

  const toggle = async (product: Product) => {
    const pending = pendingOf(product.id)
    setBusyFor(product.id, true)
    try {
      if (pending) {
        setItems((current) => current.filter((item) => item.id !== pending.id)) // optimista
        try {
          await deleteItem(listId, pending.id)
        } catch (e) {
          if (!(e instanceof ApiError && e.status === 404)) {
            setItems((current) => [...current, pending])
            throw e
          }
        }
      } else {
        const saved = await addItem(listId, { productId: product.id })
        setItems((current) => [...current.filter((item) => item.id !== saved.id), saved])
      }
    } catch (e) {
      toast.error(errorMessage(e))
    } finally {
      setBusyFor(product.id, false)
    }
  }

  return (
    <>
      <header className="sticky top-0 z-30 border-b bg-background px-4 pt-safe lg:px-8">
        <div className="mx-auto flex h-16 w-full max-w-4xl items-center gap-2">
          {back}
          <div className="min-w-0">
            <h1 className="truncate text-lg font-extrabold">{category.name}</h1>
            <p className="text-sm text-muted-foreground tabular-nums" aria-live="polite">
              {inList === 0 ? 'De la A a la Z' : `De la A a la Z, ${inList} en la lista`}
            </p>
          </div>
        </div>
      </header>

      <main className="mx-auto w-full max-w-4xl px-4 pt-2 pb-6 lg:px-8">
        {products.length === 0 ? (
          <p className="py-4 text-muted-foreground">No hay productos en esta sección.</p>
        ) : (
          <ul className="divide-y" aria-label={`${category.name}, de la A a la Z`}>
            {products.map((product) => {
              const pending = pendingOf(product.id)
              return (
                <CatalogRow
                  key={product.id}
                  pending={pending !== undefined}
                  name={product.name}
                  categoryName={product.categoryName}
                  quantity={pending?.quantity}
                  busy={busy.has(product.id)}
                  label={pending ? `${product.name} está en la lista. Toca para quitarlo` : `Apuntar ${product.name}`}
                  onClick={() => toggle(product)}
                />
              )
            })}
          </ul>
        )}
      </main>
    </>
  )
}
