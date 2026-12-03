import { describe, expect, it } from 'vitest'
import type { Product } from '@/api/types'
import { matchSearch, submitChoice } from './searchMatches'

let nextId = 1
const product = (name: string): Product => ({ id: nextId++, name, icon: '', categoryId: 1, categoryName: 'Otros' })
const names = (products: Product[]) => products.map((p) => p.name)

describe('matchSearch', () => {
  it('enseña solo lo que empieza por lo escrito, no lo que lo contiene en medio', () => {
    const { shown } = matchSearch('leche', [product('Leche entera'), product('Bebida de leche'), product('Leche de avena')])
    expect(names(shown)).toEqual(['Leche entera', 'Leche de avena'])
  })

  it('no distingue mayúsculas ni tildes', () => {
    expect(names(matchSearch('PLATANO', [product('Plátano')]).shown)).toEqual(['Plátano'])
  })

  it('la ñ es una letra propia: "pan" no enseña "Pañales"', () => {
    expect(names(matchSearch('pan', [product('Pan de molde'), product('Pañales')]).shown)).toEqual(['Pan de molde'])
    expect(names(matchSearch('pañ', [product('Pan de molde'), product('Pañales')]).shown)).toEqual(['Pañales'])
  })

  it('el plural encuentra el singular, y cuenta como el mismo nombre', () => {
    const tomate = product('Tomate')
    const { shown, exact } = matchSearch('tomates', [tomate, product('Tomate frito')])
    expect(names(shown)).toEqual(['Tomate'])
    expect(exact).toBe(tomate)
  })

  it('lo más corto que lo escrito no sale ("turrón de jijona" no enseña "Turrón")', () => {
    expect(matchSearch('turrón de jijona', [product('Turrón')]).shown).toEqual([])
  })

  it('sin texto no enseña nada', () => {
    expect(matchSearch('   ', [product('Leche')])).toEqual({ shown: [], exact: undefined })
  })
})

describe('submitChoice', () => {
  it('prefiere la coincidencia exacta aunque no sea la primera', () => {
    const leche = product('Leche')
    expect(submitChoice(matchSearch('leche', [product('Leche entera'), leche]))).toBe(leche)
  })

  it('si no hay exacta, el primero que se ve', () => {
    const entera = product('Leche entera')
    expect(submitChoice(matchSearch('lec', [entera, product('Lechuga')]))).toBe(entera)
  })

  it('si no se ve nada, se apunta tal cual (null)', () => {
    expect(submitChoice(matchSearch('kombucha', [product('Kéfir')]))).toBeNull()
  })
})
