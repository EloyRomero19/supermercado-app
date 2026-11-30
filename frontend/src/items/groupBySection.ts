import type { Item } from '../api/types'

/** Título del grupo de lo que no tiene sección (escrito a mano y sin reconocer). */
export const NO_SECTION = 'Otros'

export type SectionGroup = { name: string; items: Item[] }

/**
 * Agrupa lo que falta por sección del súper, en el orden en que llega (sortItems ya los deja en el
 * orden de los pasillos): así la lista se recorre de una pasada. Lo que no tiene sección va junto,
 * en «Otros», aunque llegara repartido.
 */
export function groupBySection(items: Item[]): SectionGroup[] {
  const groups = new Map<string, Item[]>()
  for (const item of items) {
    const name = item.categoryName ?? NO_SECTION
    const group = groups.get(name)
    if (group) group.push(item)
    else groups.set(name, [item])
  }
  return [...groups].map(([name, grouped]) => ({ name, items: grouped }))
}
