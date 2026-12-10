import type { MaybeRefOrGetter } from "vue";
import type { TypeRead, PaginatedPokemonResponse, PokemonDetailResponse, PokemonListParams } from "~/types/pokemon";

export function useMegaDexApi() {
    const config = useRuntimeConfig()
    const store = useGameContextStore()

    function usePokemonsList(params: MaybeRefOrGetter<PokemonListParams>) {
        return useFetch<PaginatedPokemonResponse>(
            () => `${config.public.apiBase}/games/${store.currentGameSlug}/pokemon`,
            {
                query: params,
                watch: [() => store.currentGameSlug],
            },
        )
    }

    function usePokemonDetail(slug: MaybeRefOrGetter<string>) {
        return useFetch<PokemonDetailResponse>(
            () => `${config.public.apiBase}/games/${store.currentGameSlug}/pokemon/${toValue(slug)}`,
        )
    }

    function useTypeList() {
        return useFetch<TypeRead[]>(
            () => `${config.public.apiBase}/games/${store.currentGameSlug}/types`
        )
    }

    return {usePokemonsList, usePokemonDetail, useTypeList}
}