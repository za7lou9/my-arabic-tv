
import re
import urllib.request
from pathlib import Path

# ==========================================
# MAGHREB TV - VERSION 3
# ==========================================

BASE = "https://iptv-org.github.io/iptv"

# Exact folder order in IPTV Smarters.
FOLDERS = [
    ("01 🇹🇳 TUNISIA", [
        f"{BASE}/countries/tn.m3u",
    ]),

    ("02 🇩🇿 ALGERIA", [
        f"{BASE}/countries/dz.m3u",
    ]),

    ("03 🇫🇷 FRANCE", [
        f"{BASE}/countries/fr.m3u",
    ]),

    ("04 🌍 ARABIC CHANNELS", [
        f"{BASE}/languages/ara.m3u",
    ]),

    ("05 🎬 MOVIES & SERIES", [
        f"{BASE}/categories/movies.m3u",
        f"{BASE}/categories/series.m3u",
    ]),

    ("06 📚 DOCUMENTARY", [
        f"{BASE}/categories/documentary.m3u",
    ]),

    ("07 ⚽ SPORTS", [
        f"{BASE}/categories/sports.m3u",
    ]),

    ("08 👨‍👩‍👧 KIDS", [
        f"{BASE}/categories/kids.m3u",
        f"{BASE}/categories/animation.m3u",
    ]),

    ("09 🎵 MUSIC", [
        f"{BASE}/categories/music.m3u",
    ]),

    ("10 🌐 INTERNATIONAL", [
        f"{BASE}/languages/eng.m3u",
        f"{BASE}/languages/spa.m3u",
        f"{BASE}/languages/fra.m3u",
        f"{BASE}/languages/deu.m3u",
        f"{BASE}/languages/ita.m3u",
        f"{BASE}/languages/por.m3u",
        f"{BASE}/languages/tur.m3u",
    ]),

    ("11 📰 NEWS", [
        f"{BASE}/categories/news.m3u",
    ]),

    ("12 🇲🇦 MOROCCO", [
        f"{BASE}/countries/ma.m3u",
    ]),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 MAGHREB-TV/3.0"
}

OUTPUT_FILE = Path(__file__).with_name("playlist.m3u")


# ==========================================
# DOWNLOAD
# ==========================================

def download(url):
    request = urllib.request.Request(
        url,
        headers=HEADERS
    )

    with urllib.request.urlopen(
        request,
        timeout=60
    ) as response:

        return response.read().decode(
            "utf-8-sig",
            errors="replace"
        )


# ==========================================
# PARSE M3U
# ==========================================

def parse_playlist(content, folder):
    lines = content.splitlines()
    channels = []

    i = 0

    while i < len(lines):
        line = lines[i].strip()

        if not line.startswith("#EXTINF:"):
            i += 1
            continue

        info = line
        extra_tags = []
        stream = ""

        j = i + 1

        while j < len(lines):
            current = lines[j].strip()

            if not current:
                j += 1
                continue

            if current.startswith("#EXTINF:"):
                break

            if current.startswith("#"):
                extra_tags.append(current)
                j += 1
                continue

            stream = current
            break

        if stream.startswith(("http://", "https://")):

            # Assign our own folder name.
            if re.search(r'group-title="[^"]*"', info):
                info = re.sub(
                    r'group-title="[^"]*"',
                    f'group-title="{folder}"',
                    info
                )
            else:
                info = info.replace(
                    ",",
                    f' group-title="{folder}",',
                    1
                )

            channels.append([
                info,
                *extra_tags,
                stream
            ])

        i = j + 1

    return channels


# ==========================================
# SORT CHANNELS
# ==========================================

def channel_name(channel):
    info = channel[0]

    if "," in info:
        return info.rsplit(",", 1)[-1].strip().lower()

    return info.lower()


def sort_channels(folder, channels):

    if "ALGERIA" in folder:

        def priority(channel):
            name = channel_name(channel)

            if "samira" in name or "سميرة" in name:
                return (0, name)

            return (1, name)

        channels.sort(key=priority)

    else:
        channels.sort(key=channel_name)

    return channels


# ==========================================
# BUILD PLAYLIST
# ==========================================

def main():

    output = ["#EXTM3U"]

    total_channels = 0
    successful_sources = 0

    for folder, urls in FOLDERS:

        print("\n================================")
        print("FOLDER:", folder)
        print("================================")

        folder_channels = []
        seen = set()

        for url in urls:

            print("Downloading:", url)

            try:
                content = download(url)
                channels = parse_playlist(content, folder)

                successful_sources += 1

                for channel in channels:

                    stream = channel[-1]

                    # Remove duplicates inside this folder.
                    if stream in seen:
                        continue

                    seen.add(stream)
                    folder_channels.append(channel)

                print("Received:", len(channels))

            except Exception as error:

                print("Source unavailable:", error)

        folder_channels = sort_channels(
            folder,
            folder_channels
        )

        for channel in folder_channels:
            output.extend(channel)

        count = len(folder_channels)
        total_channels += count

        print("Folder total:", count)

    # Never destroy the old playlist if all downloads fail.
    if successful_sources == 0 or total_channels == 0:
        raise RuntimeError(
            "No channels downloaded. Old playlist preserved."
        )

    # Write only after successful collection.
    OUTPUT_FILE.write_text(
        "\n".join(output) + "\n",
        encoding="utf-8"
    )

    print("\n================================")
    print("MAGHREB TV V3 COMPLETE")
    print("Folders:", len(FOLDERS))
    print("Channel entries:", total_channels)
    print("Output:", OUTPUT_FILE)
    print("================================")


if __name__ == "__main__":
    main()
