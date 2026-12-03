import type { Product } from '@/api/types'
import { normalize } from '@/products/drawings'

export type SearchMatches = {
  /** Lo que se enseña, en el orden del backend */
  shown: Product[]
  /** El que se llama igual que lo escrito (también en plural), si está */
  exact: Product | undefined
}

/**
 * Qué productos de los que devuelve el backend se enseñan al escribir `text` en el buscador.
 *
 * Solo lo que EMPIEZA por lo escrito ("leche" → "Leche entera"), y el singular de un plural
 * ("tomates" → "Tomate"). Lo que solo lo contiene en medio ("avena" → "Bebida de avena"), lo
 * que es más corto ("turrón de jijona" → "Turrón") o lo que se le parece (la búsqueda por
 * similitud del backend) no se enseña: despista. Sin mayúsculas ni tildes ("platano" encuentra
 * "Plátano"), pero con la ñ como letra propia ("pan" no enseña "Pañales").
 */
export function matchSearch(text: string, products: Product[]): SearchMatches {
  const wanted = normalize(text.trim())
  if (!wanted) return { shown: [], exact: undefined }
  const isSameName = (name: string) => wanted === name || wanted === `${name}s` || wanted === `${name}es`
  const strictWanted = withEnye(text.trim())
  const shown = products.filter((product) => withEnye(product.name).startsWith(strictWanted) || isSameName(normalize(product.name)))
  // Exacto también en plural: con "tomates" ya está "Tomate", apuntarlo aparte sería repetirlo
  const exact = shown.find((product) => isSameName(normalize(product.name)))
  return { shown, exact }
}

/**
 * Qué se apunta con Enter o «+»: lo que coincide exactamente; si no, el primero que se ve; si no
 * se ve nada, lo escrito tal cual (`null`).
 */
export function submitChoice({ shown, exact }: SearchMatches): Product | null {
  return exact ?? shown[0] ?? null
}

/** Como normalize (sin mayúsculas ni tildes) pero conservando la ñ: "Pañales" → "pañales", no "panales". */
function withEnye(text: string): string {
  return normalize(text.toLowerCase().replaceAll('ñ', 'nyy')).replaceAll('nyy', 'ñ')
}
