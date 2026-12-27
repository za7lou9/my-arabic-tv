
import urllib.request
import re
from pathlib import Path

BASE = "https://iptv-org.github.io/iptv"

# ALGERIA FIRST!
SOURCES = {
    "01 🇩🇿 ALGERIA": [
        f"{BASE}/countries/dz.m3u",
    ],
    "02 🇹🇳 TUNISIA": [
        f"{BASE}/countries/tn.m3u",
    ],
    "03 🇫🇷 FRANCE": [
        f"{BASE}/countries/fr.m3u",
    ],
    "04 🌍 ARABIC CHANNELS": [
        f"{BASE}/languages/ara.m3u",
    ],
    "05 🎬 MOVIES & SERIES": [
        f"{BASE}/categories/movies.m3u",
        f"{BASE}/categories/series.m3u",
    ],
    "06 📚 DOCUMENTARY": [
        f"{BASE}/categories/documentary.m3u",
    ],
    "07 ⚽ SPORTS": [
        f"{BASE}/categories/sports.m3u",
    ],
    "08 👨‍👩‍👧 KIDS": [
        f"{BASE}/categories/kids.m3u",
    ],
    "09 🎵 MUSIC": [
        f"{BASE}/categories/music.m3u",
    ],
    "10 🌐 INTERNATIONAL": [
        f"{BASE}/index.m3u",
    ],
    "11 📰 NEWS": [
        f"{BASE}/categories/news.m3u",
    ],
    "12 🇲🇦 MOROCCO": [
        f"{BASE}/countries/ma.m3u",
    ],
}

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}


def download(url):
    request = urllib.request.Request(
        url,
        headers=HEADERS
    )

    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode(
            "utf-8",
            errors="replace"
        )


def extract_channels(content, group):
    lines = content.splitlines()
    channels = []
    i = 0

    while i < len(lines):
        line = lines[i].strip()

        if not line.startswith("#EXTINF:"):
            i += 1
            continue

        info = re.sub(
            r'group-title="[^"]*"',
            f'group-title="{group}"',
            line
        )

        if 'group-title="' not in info:
            info = info.replace(
                ",",
                f' group-title="{group}",',
                1
            )

        extras = []
        stream = ""
        j = i + 1

        while j < len(lines):
            candidate = lines[j].strip()

            if not candidate:
                j += 1
                continue

            if candidate.startswith("#EXTINF:"):
                break

            if candidate.startswith("#"):
                extras.append(candidate)
                j += 1
                continue

            stream = candidate
            break

        if stream:
            channels.append([
                info,
                *extras,
                stream
            ])

        i = j + 1

    return channels


def main():
    output = ["#EXTM3U"]
    total = 0
    successful_sources = 0

    for group, urls in SOURCES.items():

        print("\nDownloading:", group)

        # Deduplicate separately inside each folder.
        seen_in_group = set()
        group_channels = []

        for url in urls:
            try:
                content = download(url)
                channels = extract_channels(content, group)

                successful_sources += 1

                for channel in channels:
                    stream = channel[-1]

                    if stream in seen_in_group:
                        continue

                    seen_in_group.add(stream)
                    group_channels.extend(channel)

            except Exception as error:
                print("Source failed:", url)
                print("Error:", error)

        output.extend(group_channels)

        count = len(seen_in_group)
        total += count

        print("Added:", count, "channels")

    if successful_sources == 0 or total == 0:
        raise RuntimeError(
            "All sources failed. Previous playlist preserved."
        )

    destination = Path(__file__).with_name("playlist.m3u")
    destination.write_text(
        "\n".join(output) + "\n",
        encoding="utf-8"
    )

    print("\n================================")
    print("MAGHREB TV UPDATE SUCCESSFUL")
    print("Folders:", len(SOURCES))
    print("Total channel entries:", total)
    print("Playlist:", destination)
    print("================================")


if __name__ == "__main__":
    main()
