import type { MaybeRefOrGetter } from "vue";
import { useGameStore } from "~/stores/gameContext";
import type { GameRead } from "~/types/game";
import type { TypeRead, PaginatedPokemonResponse, PokemonDetailResponse, PokemonListParams } from "~/types/pokemon";

export function useMegaDexApi() {
    const config = useRuntimeConfig()
    const store = useGameStore()
    const baseURL = config.public.apiBase

    function usePokemonsList(params: MaybeRefOrGetter<PokemonListParams>) {
        return useFetch<PaginatedPokemonResponse>(
            () => `${baseURL}/games/${store.currentGameSlug}/pokemon`,
            {
                query: params,
                watch: [() => store.currentGameSlug],
            },
        )
    }

    function usePokemonDetail(slug: MaybeRefOrGetter<string>) {
        return useFetch<PokemonDetailResponse>(
            () => `${baseURL}/games/${store.currentGameSlug}/pokemon/${toValue(slug)}`,
            {
                watch: [() => store.currentGameSlug]
            }
        )
    }

    function useTypeList() {
        return useFetch<TypeRead[]>(
            () => `${baseURL}/games/${store.currentGameSlug}/types`,
            {
                watch: [() => store.currentGameSlug]
            }
        )
    }

    const getGames = async (): Promise<GameRead[]> => {
    return await $fetch<GameRead[]>('/games', {
            baseURL
        })
    }

    return {usePokemonsList, usePokemonDetail, useTypeList, getGames}
}