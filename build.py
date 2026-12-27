
import urllib.request
from pathlib import Path

SOURCES = {
    "01 TUNISIA": "https://iptv-org.github.io/iptv/countries/tn.m3u",
    "02 ALGERIA": "https://iptv-org.github.io/iptv/countries/dz.m3u",
    "03 ARABIC": "https://iptv-org.github.io/iptv/languages/ara.m3u",
    "04 DOCUMENTARY": "https://iptv-org.github.io/iptv/categories/documentary.m3u",
    "05 SPORTS": "https://iptv-org.github.io/iptv/categories/sports.m3u",
    "06 FRANCE": "https://iptv-org.github.io/iptv/countries/fr.m3u",
}

seen = set()
output = ["#EXTM3U"]

for group, url in SOURCES.items():
    print("Downloading:", group)
    request = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        content = response.read().decode("utf-8", errors="replace")

    lines = content.splitlines()
    i = 0

    while i < len(lines):
        line = lines[i].strip()

        if line.startswith("#EXTINF:"):
            info = line
            stream = ""

            j = i + 1
            while j < len(lines):
                candidate = lines[j].strip()
                if candidate and not candidate.startswith("#"):
                    stream = candidate
                    break
                j += 1

            if stream and stream not in seen:
                seen.add(stream)

                # Give each source its own easy-to-find TV group.
                import re
                info = re.sub(
                    r'group-title="[^"]*"',
                    f'group-title="{group}"',
                    info
                )
                if 'group-title="' not in info:
                    info = info.replace(
                        ",", f' group-title="{group}",', 1
                    )

                output.extend([info, stream])

            i = j
        i += 1

Path("playlist.m3u").write_text(
    "\n".join(output) + "\n", encoding="utf-8"
)

print("Finished:", len(seen), "unique streams")
