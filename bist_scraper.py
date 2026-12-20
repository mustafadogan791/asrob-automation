"""
bist_scraper.py
GitHub Actions ile her işlem günü 18:40 Türkiye saatinde (15:40 UTC) çalışır.
BIST kapanışlarını tam işlem günü doğrulamasıyla Yahoo Finance'den çeker;
hisselerde Yahoo veri vermezse tarih doğrulamalı Bigpara'yı yedek kullanır.
"""

import argparse
import os
import time
from datetime import date, datetime, timedelta
import requests
import yfinance as yf
from zoneinfo import ZoneInfo
from supabase import create_client, Client
from price_integrity import (
    PriceQuote,
    extract_bigpara_quotes,
    extract_borsa_current_before_quote,
)
from market_holidays import is_market_day
from poll_calendar import upcoming_business_days
from settlement_calendar import latest_closed_business_day
from bist_constituents import CURRENT_BIST100_STOCKS, stocks_for_settlement_date

# Supabase
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise Exception("❌ Supabase credentials bulunamadı!")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

BIGPARA_DETAIL_URL = (
    "https://bigpara.hurriyet.com.tr/api/v1/borsa/hisseyuzeysel/{symbol}"
)
BORSA_CURRENT_BEFORE_URL = (
    "https://www.borsaistanbul.com/graphic.php"
    "?veriTuru=current-before&indexCode={symbol}"
)
HTTP_TIMEOUT_SECONDS = 15

http = requests.Session()
http.headers.update({
    'Accept': 'application/json, text/plain, */*',
    'Referer': 'https://bigpara.hurriyet.com.tr/borsa/hisse-fiyatlari/',
    'User-Agent': (
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 '
        '(KHTML, like Gecko) Chrome/126.0 Safari/537.36'
    ),
})

ISTANBUL_TZ = ZoneInfo('Europe/Istanbul')

# ============================================================
# SEMBOLLER
# ============================================================

BENCHMARKS = ['XU100', 'XU030', 'XTUMY']

STOCKS = CURRENT_BIST100_STOCKS

EXPECTED_PRICE_COUNT = len(BENCHMARKS) + len(STOCKS)

# ============================================================
# FİYAT ÇEKME (Tarih doğrulamalı Yahoo + hisselerde Bigpara yedeği)
# ============================================================

def fetch_bigpara_quote(symbol: str, target_date: date) -> PriceQuote | None:
    """Fetch a Bigpara quote only when its own timestamp matches target_date."""
    for attempt in range(1, 4):
        try:
            response = http.get(
                BIGPARA_DETAIL_URL.format(symbol=symbol),
                timeout=HTTP_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            quotes = extract_bigpara_quotes(response.json(), symbol)
            matching = [quote for quote in quotes if quote.as_of_date == target_date]
            if matching:
                quote = matching[0]
                return PriceQuote(round(quote.price, 4), quote.source, target_date)

            dates = sorted({quote.as_of_date.isoformat() for quote in quotes})
            detail = ', '.join(dates) if dates else 'tarihli fiyat yok'
            print(
                f"  ⚠️  {symbol}: Bigpara verisi {target_date} gününe ait değil "
                f"({detail})"
            )
            return None
        except (requests.RequestException, ValueError) as exc:
            print(f"  ⚠️  {symbol}: Bigpara deneme {attempt}/3 başarısız ({exc})")
            if attempt < 3:
                time.sleep(attempt)
    return None


def fetch_yahoo_quote(symbol: str, target_date: date) -> PriceQuote | None:
    """Fetch the unadjusted Yahoo close for the exact requested trading date."""
    try:
        ticker = yf.Ticker(f"{symbol}.IS")
        hist = ticker.history(
            start=target_date.isoformat(),
            end=(target_date + timedelta(days=1)).isoformat(),
            auto_adjust=False,
        )
        if not hist.empty and 'Close' in hist:
            row_date = hist.index[-1].date()
            if row_date != target_date:
                print(
                    f"  ⚠️  {symbol}: Yahoo verisi {target_date} yerine "
                    f"{row_date} gününe ait"
                )
                return None
            price = round(float(hist['Close'].iloc[-1]), 4)
            return PriceQuote(price, 'yahoo_finance', row_date)
        return None
    except Exception as e:
        print(f"  ⚠️  {symbol}: {e}")
        return None


def fetch_borsa_istanbul_quote(
    symbol: str,
    target_date: date,
) -> PriceQuote | None:
    """Fetch an exact-date benchmark close from Borsa Istanbul."""
    for attempt in range(1, 4):
        try:
            response = http.get(
                BORSA_CURRENT_BEFORE_URL.format(symbol=symbol),
                timeout=HTTP_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            quote = extract_borsa_current_before_quote(
                response.json(), symbol, target_date
            )
            if quote is not None:
                return PriceQuote(round(quote.price, 4), quote.source, target_date)
            print(
                f"  ⚠️  {symbol}: Borsa Istanbul verisi "
                f"{target_date} gunune ait degil"
            )
            return None
        except (requests.RequestException, ValueError) as exc:
            print(
                f"  ⚠️  {symbol}: Borsa Istanbul deneme "
                f"{attempt}/3 basarisiz ({exc})"
            )
            if attempt < 3:
                time.sleep(attempt)
    return None


def fetch_price(symbol: str, kind: str, target_date: date) -> PriceQuote | None:
    """Prefer Yahoo's exact-date close; use dated Bigpara only as stock backup."""
    yahoo_quote = fetch_yahoo_quote(symbol, target_date)
    if yahoo_quote is not None:
        return yahoo_quote

    if kind == 'benchmark':
        borsa_quote = fetch_borsa_istanbul_quote(symbol, target_date)
        if borsa_quote is not None:
            return borsa_quote

    if kind == 'stock':
        bigpara_quote = fetch_bigpara_quote(symbol, target_date)
        if bigpara_quote is not None:
            return bigpara_quote

    return None

# ============================================================
# POLL OLUŞTURMA (Her gün yeni poll'lar)
# ============================================================

def create_daily_polls(date_str: str):
    """Bugünün poll'larını oluştur (yoksa)"""
    existing = supabase.table('polls').select('id').eq('date', date_str).limit(1).execute()
    if existing.data:
        print(f"✅ {date_str} için poll'lar zaten var ({len(existing.data)} kayıt)")
        return

    print(f"📋 {date_str} için yeni poll'lar oluşturuluyor...")

    benchmarks = [
        {'symbol': 'XU100', 'name': 'BIST 100'},
        {'symbol': 'XU030', 'name': 'BIST 30'},
        {'symbol': 'XTUMY', 'name': 'BIST Tüm-100'},
    ]

    benchmark_polls = [
        {'date': date_str, 'symbol': b['symbol'], 'kind': 'benchmark',
         'question': f"{b['name']} ({b['symbol']}) yarın nasıl kapanır?",
         'positive_count': 0, 'neutral_count': 0, 'negative_count': 0}
        for b in benchmarks
    ]

    stock_polls = [
        {'date': date_str, 'symbol': s, 'kind': 'stock',
         'question': f"{s} yarın nasıl kapanır?",
         'positive_count': 0, 'neutral_count': 0, 'negative_count': 0}
        for s in STOCKS
    ]

    supabase.table('polls').insert(benchmark_polls).execute()
    supabase.table('polls').insert(stock_polls).execute()
    print(f"✅ {len(benchmark_polls) + len(stock_polls)} poll oluşturuldu!")

# ============================================================
# ANA FONKSIYON
# ============================================================

def fetch_and_store_prices(date_str: str, use_current_list: bool = False):
    """Kapanış fiyatlarını çek ve günlük fiyat tablosuna kaydet."""
    print(f"\n{'='*60}")
    print(f"🔄 BIST Kapanış Fiyatları - {date_str}")
    print(f"{'='*60}\n")

    target_date = date.fromisoformat(date_str)
    if not is_market_day(target_date):
        raise ValueError(f'{date_str} işlem günü değil; fiyat yazılmadı.')

    settlement_stocks = (
        CURRENT_BIST100_STOCKS
        if use_current_list
        else stocks_for_settlement_date(target_date)
    )
    all_symbols = (
        [(symbol, 'benchmark') for symbol in BENCHMARKS]
        + [(symbol, 'stock') for symbol in settlement_stocks]
    )
    success = 0
    fail = 0

    for symbol, kind in all_symbols:
        quote = fetch_price(symbol, kind, target_date)
        if quote is not None:
            supabase.table('daily_prices').upsert({
                'symbol': symbol,
                'date': quote.as_of_date.isoformat(),
                'close_price': quote.price,
                'source': quote.source,
            }, on_conflict='symbol,date').execute()
            success += 1
            print(
                f"  ✅ {symbol}: {quote.price:.2f} TL "
                f"({quote.source}, {quote.as_of_date})"
            )
        else:
            fail += 1
            print(f"  ❌ {symbol}: Fiyat bulunamadı")

    print(f"\n🎉 Fiyat çekme tamamlandı: {success} başarılı, {fail} başarısız")
    if success != EXPECTED_PRICE_COUNT:
        raise RuntimeError(
            f'Fiyat seti eksik: {success}/{EXPECTED_PRICE_COUNT}. '
            'Puanlama ve bildirim durduruldu; telafi çalışması yeniden deneyecek.'
        )


def main(
    mode: str,
    requested_date: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    use_current_list: bool = False,
):
    if start_date or end_date:
        if mode != 'prices':
            raise ValueError('Tarih aralığı yalnızca prices modu ile kullanılabilir.')
        if not start_date or not end_date:
            raise ValueError('--start-date ve --end-date birlikte verilmelidir.')
        first_day = date.fromisoformat(start_date)
        last_day = date.fromisoformat(end_date)
        if first_day > last_day:
            raise ValueError('Başlangıç tarihi bitiş tarihinden sonra olamaz.')

        current_day = first_day
        processed_days = []
        while current_day <= last_day:
            if is_market_day(current_day):
                fetch_and_store_prices(
                    current_day.isoformat(),
                    use_current_list=use_current_list,
                )
                processed_days.append(current_day.isoformat())
            current_day += timedelta(days=1)
        print(
            '✅ Fiyat aralığı tamamlandı: '
            + ', '.join(processed_days)
        )
        return

    today = (
        date.fromisoformat(requested_date)
        if requested_date
        else latest_closed_business_day()
    )
    today_str = today.isoformat()

    if mode in ('prices', 'all'):
        fetch_and_store_prices(today_str, use_current_list=use_current_list)

    if mode in ('polls', 'all'):
        # Supabase pg_cron normal akışta yalnızca sonraki işlem gününü açar.
        # Bu komut sadece elle yedek olarak çalıştırıldığında aynı davranışı korur.
        poll_dates = upcoming_business_days(today, count=1)
        for poll_date in poll_dates:
            create_daily_polls(poll_date.isoformat())
        print(
            "✅ Önümüzdeki işlem günü anketleri hazır: "
            + ", ".join(day.isoformat() for day in poll_dates)
        )

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        '--mode',
        choices=['prices', 'polls', 'all'],
        default='all',
        help='18:40 prices; polls ayrı takvimle açılır; all yalnızca elle test içindir.',
    )
    parser.add_argument(
        '--date',
        help='Fiyat geri doldurma testi için hedef işlem günü (YYYY-MM-DD).',
    )
    parser.add_argument(
        '--start-date',
        help='Fiyat geri doldurma aralığının ilk günü (YYYY-MM-DD).',
    )
    parser.add_argument(
        '--end-date',
        help='Fiyat geri doldurma aralığının son günü (YYYY-MM-DD).',
    )
    parser.add_argument(
        '--use-current-list',
        action='store_true',
        help='Eski bir tarihi güncel BIST 100 bileşenleriyle geri doldur.',
    )
    args = parser.parse_args()
    main(
        args.mode,
        args.date,
        args.start_date,
        args.end_date,
        args.use_current_list,
    )
