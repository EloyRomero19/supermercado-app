import { describe, expect, it } from 'vitest'
import { keyboardInset } from './keyboard'

describe('keyboardInset', () => {
  it('sin teclado, no tapa nada', () => {
    expect(keyboardInset(844, { height: 844, offsetTop: 0 })).toBe(0)
  })

  it('con el teclado abierto, tapa lo que queda por debajo de lo que se ve', () => {
    expect(keyboardInset(844, { height: 508, offsetTop: 0 })).toBe(336)
  })

  it('si Safari ha desplazado lo que se ve hacia abajo, lo descuenta', () => {
    expect(keyboardInset(844, { height: 508, offsetTop: 120 })).toBe(216)
  })

  it('nunca es negativo y redondea los decimales', () => {
    expect(keyboardInset(844, { height: 850.4, offsetTop: 0 })).toBe(0)
    expect(keyboardInset(844, { height: 507.6, offsetTop: 0 })).toBe(336)
  })
})
