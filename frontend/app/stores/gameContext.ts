import { defineStore } from "pinia"
import type { GameRead } from "~/types/game"

export const useGameStore = defineStore('game', () => {
    // State
    const games = ref<GameRead[]>([])
    const currentGameSlug = ref<string | null>(null)
    let locale = ref<'en' | 'es'> ('en');

    // Getters
    const currentGame = computed<GameRead | null>(() =>  {
        if (!currentGameSlug.value) return null
        return games.value.find((item) => item.slug === currentGameSlug.value) ?? null
    })

    const getGameTitle = (): string => {
        if (!currentGame.value) return currentGameSlug.value ?? ''
        return (
            localize(currentGame.value.names, locale.value, currentGame.value.slug)
        )
    }

    // Actions
    function setGames(list: GameRead[]){
        games.value = list
    }

    function setCurrentGame(slug: string | null){
        currentGameSlug.value = slug
    }

    function setLocale(new_locale: 'en' | 'es') {
        locale.value = new_locale
    }

    function localize(names: LocalizedMap | undefined, locale: string, slug: string): string {
        if (!names) return slug
        return names[locale] || names.en || names.es || slug
    }

    return {
        games,
        currentGameSlug,
        currentGame,
        getGameTitle,
        setGames,
        setCurrentGame,
        setLocale,
        locale,
        localize
    }
}) 