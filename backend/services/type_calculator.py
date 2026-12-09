from db.models.core import Type


def compute_defensive_type_advantatge(
    all_types: list[Type],
    defender_type_ids: list[Type],
    factor_map: dict[tuple[int, int], int],
) -> list[tuple[Type, float]]:
    results: list[tuple[Type, float]] = []
    
    # Miramos todos los tipos como atacantes
    for attacker in all_types:
        multiplier = 1.0
        # Por cada tipo del pokemon defensor, miramos el diccionario de factor_map, para ver si el multiplier, si no se encuentra ponemos por defecto 100
        for defender_id in defender_type_ids:
            raw_factor = factor_map.get((attacker.id, defender_id), 100)
            multiplier *= raw_factor / 100.0
        
        # Una vez hemos mirado por los dos tipos, guardamos el resultado y miramos el siguiente tipo atacante 
        results.append((attacker, multiplier))
    
    return results