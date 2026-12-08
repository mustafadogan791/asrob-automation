"""Official BIST 100 constituents and the one-day rollout transition."""

from datetime import date


# Polls opened before this deployment still contain the former constituent
# set. Keep 8 December settlement compatible, then use the official Q4 list.
CURRENT_LIST_START_DATE = date(2026, 12, 8)

PREVIOUS_BIST100_STOCKS = [
    'AKBNK', 'AKSA', 'AKSEN', 'ALARK', 'ALTNY', 'ANSGR', 'AEFES', 'ARCLK',
    'ASELS', 'ASTOR', 'BALSU', 'BTCIM', 'BSOKE', 'BERA', 'BIMAS', 'BRSAN',
    'BRYAT', 'CCOLA', 'CVKMD', 'CWENE', 'CANTE', 'CIMSA', 'DAPGM', 'DSTKF',
    'DOHOL', 'DOAS', 'EFOR', 'ECILC', 'EKGYO', 'ENJSA', 'ENERY', 'ENKAI',
    'EREGL', 'ESEN', 'EUREN', 'EUPWR', 'FENER', 'FROTO', 'GSRAY', 'GENIL',
    'GESAN', 'GRTHO', 'GUBRF', 'GLRMK', 'GRSEL', 'SAHOL', 'HEKTS', 'IEYHO',
    'ISMEN', 'IZENR', 'KRDMD', 'KTLEV', 'KLRHO', 'KCHOL', 'KUYAS', 'MAGEN',
    'MAVI', 'MIATK', 'MGROS', 'MPARK', 'OBAMS', 'ODAS', 'ODINE', 'OTKAR',
    'OYAKC', 'PASEU', 'PSGYO', 'PAHOL', 'PATEK', 'PGSUS', 'PETKM', 'QUAGR',
    'RALYH', 'REEDR', 'SARKY', 'SASA', 'SKBNK', 'SOKM', 'TAVHL', 'TKFEN',
    'TOASO', 'TRMET', 'TRENJ', 'TUKAS', 'TCELL', 'TUPRS', 'TRALT', 'THYAO',
    'GARAN', 'HALKB', 'ISCTR', 'TSKB', 'TURSG', 'SISE', 'VAKBN', 'TTKOM',
    'ULKER', 'VESTL', 'YKBNK', 'ZOREN',
]

CURRENT_BIST100_STOCKS = [
    'AEFES', 'AGHOL', 'AHGAZ', 'AKBNK', 'AKCNS', 'AKFYE', 'AKSA', 'AKSEN',
    'ALARK', 'ALBRK', 'ALTNY', 'ANHYT', 'ANSGR', 'ARCLK', 'ASELS', 'ASTOR',
    'AYGAZ', 'BERA', 'BIMAS', 'BINHO', 'BRSAN', 'BRYAT', 'BTCIM', 'CANTE',
    'CCOLA', 'CIMSA', 'CVKMD', 'CWENE', 'DOAS', 'DOHOL', 'ECILC', 'ECZYT',
    'EGEEN', 'EGGUB', 'EKGYO', 'ENERY', 'ENJSA', 'ENKAI', 'ENTRA', 'EREGL',
    'EUREN', 'FENER', 'FROTO', 'GARAN', 'GLRMK', 'GLYHO', 'GRSEL', 'GUBRF',
    'GWIND', 'HALKB', 'HEKTS', 'ISCTR', 'ISDMR', 'ISMEN', 'KARSN', 'KATMR',
    'KCAER', 'KCHOL', 'KORDS', 'KRDMD', 'LMKDC', 'MAVI', 'MGROS', 'MPARK',
    'OBAMS', 'ODAS', 'OTKAR', 'OYAKC', 'PAHOL', 'PETKM', 'PGSUS', 'RGYAS',
    'RYSAS', 'SAHOL', 'SASA', 'SISE', 'SNGYO', 'SOKM', 'TABGD', 'TAVHL',
    'TCELL', 'TCKRC', 'THYAO', 'TKFEN', 'TOASO', 'TRALT', 'TRENJ', 'TRGYO',
    'TRMET', 'TSKB', 'TTKOM', 'TTRAK', 'TUKAS', 'TUPRS', 'TURSG', 'ULKER',
    'VAKBN', 'VESTL', 'YKBNK', 'ZOREN',
]


def stocks_for_settlement_date(target_date: date) -> list[str]:
    """Use the official active list while preserving older backfills."""
    if target_date < CURRENT_LIST_START_DATE:
        return PREVIOUS_BIST100_STOCKS
    return CURRENT_BIST100_STOCKS
