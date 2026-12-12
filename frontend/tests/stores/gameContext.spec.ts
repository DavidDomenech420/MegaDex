import { beforeEach, describe, expect, it } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { useGameStore } from '../../app/stores/gameContext'

const games = [
  {
    id: 1,
    slug: 'rojo',
    names: { es: 'Rojo', en: 'Red' },
    cover_url: null,
    generation_id: 1,
    generation_names: { es: 'Generacion I', en: 'Generation I' },
  },
  {
    id: 9,
    slug: 'esmeralda',
    names: { es: 'Esmeralda', en: 'Emerald' },
    cover_url: null,
    generation_id: 3,
    generation_names: { es: 'Generacion III', en: 'Generation III' },
  },
]

describe('gameContext store', () => {
  beforeEach(() => setActivePinia(createPinia()))

  it('starts empty', () => {
    const store = useGameStore()
    expect(store.games).toEqual([])
    expect(store.currentGameSlug).toBeNull()
    expect(store.currentGame).toBeNull()
  })

  it('stores the catalog and resolves the active game', () => {
    const store = useGameStore()
    store.setGames(games)
    store.setCurrentGame('esmeralda')

    expect(store.games).toEqual(games)
    expect(store.currentGame?.slug).toBe('esmeralda')
  })

  it('returns null for an unknown active slug', () => {
    const store = useGameStore()
    store.setGames(games)
    store.setCurrentGame('juego-falso')

    expect(store.currentGame).toBeNull()
  })

  it('changes locale and localizes with fallbacks', () => {
    const store = useGameStore()
    store.setLocale('en')
    expect(store.localize({ es: 'Agua', en: 'Water' }, 'en', 'water')).toBe('Water')

    store.setLocale('es')
    expect(store.localize({ en: 'Water' }, 'es', 'water')).toBe('Water')
    expect(store.localize({ es: 'Agua' }, 'de', 'water')).toBe('Agua')
    expect(store.localize(undefined, 'es', 'water')).toBe('water')
  })
})
