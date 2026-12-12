import { useGameStore } from "~/stores/gameContext"

export default defineNuxtRouteMiddleware(async (to) => {
    const gameStore = useGameStore()
    const { getGames } = useMegaDexApi()

    // Extraer el parametro dinamico de la ruta
    const rawSlug = to.params.game
    const gameSlug = Array.isArray(rawSlug) ? rawSlug[0] : rawSlug

    // Si la ruta no tiene parametro de game limpiamos y salimos
    if (!gameSlug) {
        gameStore.setCurrentGame(null)
        return
    }

    // Cargar el catálogo si aun no esta en Pinia
    if (gameStore.games.length === 0){
        try{
            const data = await getGames()
            gameStore.setGames(data)
        } catch {
            return abortNavigation(
                createError({
                    statusCode: 502,
                    statusMessage: "Couldn't load the games"
                })
            )
        }
    }

    // Validar que el slug de la URL existe en la base de datos
    const exists = gameStore.games.some((item) => item.slug === gameSlug)

    if (!exists) {
        return abortNavigation(
            createError({
                statusCode: 404,
                statusMessage: `Game ${gameSlug} not found`
            })
        )
    }

    // Sincronizamos el store con la URL
    gameStore.setCurrentGame(gameSlug)
})