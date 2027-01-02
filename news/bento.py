"""Cálculo del patrón Bento para cerrar la grilla sin filas huérfanas."""


def bento_layout(items_count: int, featured_first: bool = False) -> dict:
    """Devuelve el patrón y los spans de cierre para 4 y 2 columnas.

    - 8 ítems con destacada: 2x2 + 6 normales + 2x1 = 4x3 exacto (y 2x6 en tablet).
    - Bloques completos de 8 sin destacada: filas exactas.
    - Bloques parciales: la última tarjeta absorbe las columnas sobrantes.
    """
    if items_count == 8 and featured_first:
        return {
            "bento_pattern": "featured",
            "bento_fill_span_desktop": 1,
            "bento_fill_span_tablet": 1,
        }

    if items_count > 0 and items_count % 8 == 0:
        return {
            "bento_pattern": "regular",
            "bento_fill_span_desktop": 1,
            "bento_fill_span_tablet": 1,
        }

    rem4 = items_count % 4
    rem2 = items_count % 2
    return {
        "bento_pattern": "partial",
        "bento_fill_span_desktop": (5 - rem4) if rem4 else 1,
        "bento_fill_span_tablet": (3 - rem2) if rem2 else 1,
    }
