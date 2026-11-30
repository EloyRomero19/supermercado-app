import { describe, expect, it } from 'vitest'
import type { Item } from '../api/types'
import { groupBySection, NO_SECTION } from './groupBySection'
import { sortItems } from './sortItems'

function item(name: string, categoryName: string | null, categoryOrder: number | null): Item {
  return {
    id: name, productId: null, name, icon: null, categoryId: null, categoryName, categoryOrder, quantity: 1, note: null,
    addedByName: null, createdAt: '',
  }
}

const names = (groups: ReturnType<typeof groupBySection>) => groups.map((g) => [g.name, g.items.map((i) => i.name)])

describe('groupBySection', () => {
  it('agrupa por sección respetando el orden de los pasillos', () => {
    const groups = groupBySection(
      sortItems([item('Leche', 'Lácteos y huevos', 5), item('Tomate', 'Frutas y verduras', 1), item('Ajo', 'Frutas y verduras', 1)]),
    )
    expect(names(groups)).toEqual([
      ['Frutas y verduras', ['Ajo', 'Tomate']],
      ['Lácteos y huevos', ['Leche']],
    ])
  })

  it('junta lo que no tiene sección en «Otros»', () => {
    const groups = groupBySection([item('Pilas', null, null), item('Pan', 'Panadería', 6), item('Velas', null, null)])
    expect(names(groups)).toEqual([
      [NO_SECTION, ['Pilas', 'Velas']],
      ['Panadería', ['Pan']],
    ])
  })

  it('sin productos no hay grupos', () => {
    expect(groupBySection([])).toEqual([])
  })
})
