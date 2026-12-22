import type { MaybeRefOrGetter } from "vue";
import { useGameStore } from "~/stores/gameContext";
import type { GameRead } from "~/types/game";
import type { TypeChartResponse, TypeRead, PaginatedPokemonResponse, PokemonDetailResponse, PokemonListParams, PokemonMovesResponse } from "~/types/pokemon";
import type { AbilityListParams, PaginatedAbilityResponse } from "~/types/abilities";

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

    function useTypeChart() {
        return useFetch<TypeChartResponse>(
            () => `${baseURL}/games/${store.currentGameSlug}/type-chart`,
            {
                watch: [() => store.currentGameSlug],
            },
        )
    }

    const getGames = async (): Promise<GameRead[]> => {
    return await $fetch<GameRead[]>('/games', {
            baseURL
        })
    }

    function useMovesList(params: MaybeRefOrGetter<MoveListParams>) {
        return useFetch<PaginatedMoveResponse>(
            () => `${baseURL}/games/${store.currentGameSlug}/moves`,
            {
                query: params,
                watch: [() => store.currentGameSlug],
            },
        )
    }

    function useMoveDetail(slug: MaybeRefOrGetter<string>) {
        return useFetch<MoveDetailResponse>(
            () => `${baseURL}/games/${store.currentGameSlug}/moves/${toValue(slug)}`,
            {
                watch: [() => store.currentGameSlug]
            }
        )
    }

    function useAbilitiesList(params: MaybeRefOrGetter<AbilityListParams>) {
        return useFetch<PaginatedAbilityResponse>(
            () => `${baseURL}/games/${store.currentGameSlug}/abilities`,
            {
                query: params,
                watch: [() => store.currentGameSlug],
            },
        )
    }

    function usePokemonMoves(slug: MaybeRefOrGetter<string>) {
        return useFetch<PokemonMovesResponse>(
            () => `${baseURL}/games/${store.currentGameSlug}/pokemon/${toValue(slug)}/moves`,
            {
                watch: [() => store.currentGameSlug]
            }
        )
    }

    return {usePokemonsList, usePokemonDetail, useTypeList, useTypeChart, getGames, useMovesList, useMoveDetail, useAbilitiesList, usePokemonMoves}
}