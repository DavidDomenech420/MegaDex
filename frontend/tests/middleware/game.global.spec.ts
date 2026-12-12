import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'

const getGames = vi.fn()

vi.mock('../../app/composables/useMegaDexApi', () => ({
  useMegaDexApi: () => ({ getGames }),
}))

Object.assign(globalThis, {
  defineNuxtRouteMiddleware: (handler: unknown) => handler,
  createError: (value: unknown) => value,
  abortNavigation: (value: unknown) => value,
  useMegaDexApi: () => ({ getGames }),
})

import { useGameStore } from '../../app/stores/gameContext'
import middleware from '../../app/middleware/game.global'

const games = [
  { id: 9, slug: 'esmeralda', names: { es: 'Esmeralda', en: 'Emerald' }, cover_url: null, generation_id: 3, generation_names: { es: 'Generacion III', en: 'Generation III' } },
]

describe('game global middleware', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    getGames.mockReset()
  })

  it('clears the game on routes without a game parameter', async () => {
    const store = useGameStore()
    store.setCurrentGame('esmeralda')

    await middleware({ params: {} } as never)

    expect(store.currentGameSlug).toBeNull()
    expect(getGames).not.toHaveBeenCalled()
  })

  it('loads and sets a valid game', async () => {
    getGames.mockResolvedValue(games)
    const store = useGameStore()

    await middleware({ params: { game: 'esmeralda' } } as never)

    expect(getGames).toHaveBeenCalledTimes(1)
    expect(store.games).toEqual(games)
    expect(store.currentGameSlug).toBe('esmeralda')
  })

  it('reuses an already loaded catalog', async () => {
    const store = useGameStore()
    store.setGames(games)

    await middleware({ params: { game: 'esmeralda' } } as never)

    expect(getGames).not.toHaveBeenCalled()
    expect(store.currentGameSlug).toBe('esmeralda')
  })

  it('aborts navigation for an unknown game', async () => {
    getGames.mockResolvedValue(games)

    await expect(
      middleware({ params: { game: 'juego-falso' } } as never),
    ).rejects.toMatchObject({ statusCode: 404 })
  })

  it('aborts navigation with 502 when loading fails', async () => {
    getGames.mockRejectedValue(new Error('network'))

    await expect(
      middleware({ params: { game: 'esmeralda' } } as never),
    ).rejects.toMatchObject({ statusCode: 502 })
  })
})
