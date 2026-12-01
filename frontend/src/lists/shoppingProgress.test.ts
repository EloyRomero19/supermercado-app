import { describe, expect, it } from 'vitest'
import { initialPeak, nextPeak } from './shoppingProgress'

describe('initialPeak', () => {
  it('sigue la tanda guardada', () => {
    expect(initialPeak(8, 5)).toBe(8)
  })

  it('si ahora hay más cosas que lo guardado (o nada guardado), el total es lo que hay', () => {
    expect(initialPeak(3, 5)).toBe(5)
    expect(initialPeak(null, 5)).toBe(5)
  })

  it('con la lista vacía no hay tanda', () => {
    expect(initialPeak(8, 0)).toBe(0)
  })
})

describe('nextPeak', () => {
  it('quitar no baja el total: la barra avanza', () => {
    expect(nextPeak(8, 5, 4)).toBe(8)
  })

  it('apuntar por encima del total lo sube', () => {
    expect(nextPeak(8, 8, 9)).toBe(9)
    expect(nextPeak(8, 5, 6)).toBe(8)
  })

  it('al vaciarse mantiene el total (la barra baja a cero)', () => {
    expect(nextPeak(8, 1, 0)).toBe(8)
  })

  it('lo primero que se apunta tras vaciarla empieza una tanda nueva', () => {
    expect(nextPeak(8, 0, 1)).toBe(1)
  })

  it('deshacer tras quitar lo último sigue la misma tanda', () => {
    expect(nextPeak(8, 0, 1, true)).toBe(8)
  })

  it('deshacer con la lista sin vaciar no cambia nada', () => {
    expect(nextPeak(8, 4, 5, true)).toBe(8)
  })
})
