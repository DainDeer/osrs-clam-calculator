import requests

headers = {"User-Agent": "Giant Clam Calculator Project - testing locally"}
mapping_data = requests.get("https://prices.runescape.wiki/api/v1/osrs/mapping", headers=headers).json()
volume_data = requests.get("https://prices.runescape.wiki/api/v1/osrs/5m", headers=headers).json()['data']

VOLUME_THRESHOLD = 0

PEARL_TYPES = [
    ("Small pearl",       202,    996,     600),
    ("Shiny pearl",       1005,   1920,    3000),
    ("Bright pearl",      2040,   4800,    6000),
    ("Big pearl",         5400,   9984,    15000),
    ("Huge pearl",        10200,  19200,   30000),
    ("Enormous pearl",    20400,  49800,   60000),
    ("Shimmering pearl",  50000,  96000,   150000),
    ("Glistening pearl",  112500, 183000,  300000),
    ("Brilliant pearl",   240000, 480000,  600000),
    ("Radiant pearl",     540000, 1000000, 1500000),
]

for pearl_name, min_alch, max_alch, pearl_value in PEARL_TYPES:
    eligible_items = []

    for item in mapping_data:
        item_id = str(item.get('id'))
        high_alch = item.get('highalch', 0)

        if high_alch and min_alch <= high_alch <= max_alch:
            if item_id in volume_data:
                volume_stats = volume_data[item_id]
                total_volume = volume_stats.get('highPriceVolume', 0) + volume_stats.get('lowPriceVolume', 0)
                low_price = volume_stats.get('avgLowPrice') or volume_stats.get('avgHighPrice')
                if total_volume >= VOLUME_THRESHOLD and low_price:
                    eligible_items.append({
                        'name': item['name'],
                        'high_alch': high_alch,
                        'volume': total_volume,
                        'low_price': low_price,
                        'profit': pearl_value - low_price,
                    })

    eligible_items.sort(key=lambda x: x['low_price'])

    print(f"\n--- {pearl_name} (value {pearl_value:,} | alch range {min_alch:,}–{max_alch:,}) ---")
    if eligible_items:
        for i in eligible_items[:10]:
            print(f"  {i['name']} - GE Low: {i['low_price']:,} - Profit: {i['profit']:,} - Alch: {i['high_alch']:,} - Volume: {i['volume']:,}")
    else:
        print("  No items found.")
