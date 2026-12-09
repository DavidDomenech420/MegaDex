import { defineStore } from "pinia"
import type { LocalizedMap } from "~/types/pokemon"

export const useGameContextStore = defineStore('gameContext', () => {
    const currentGameSlug = ref<string>('esmeralda')

    function setGame(slug: string){
        currentGameSlug.value = slug
    }

    function localize(names: LocalizedMap | undefined, locale: string, slug: string): string {
        if (!names) return slug
        return names[locale] || names.en || names.es || slug
    }

    return {
        currentGameSlug,
        setGame,
        localize
    }
}) 