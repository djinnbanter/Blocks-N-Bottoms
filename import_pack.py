import json, re, shutil, subprocess, zipfile
from pathlib import Path

PACKWIZ = shutil.which("packwiz") or str(Path("packwiz.exe").resolve())

with zipfile.ZipFile("existing.mrpack") as z:
    index = json.loads(z.read("modrinth.index.json"))
    for member in z.namelist():
        for prefix in ("overrides/", "client-overrides/"):
            if member.startswith(prefix) and not member.endswith("/"):
                dest = Path(member[len(prefix):])
                dest.parent.mkdir(parents=True, exist_ok=True)
                with z.open(member) as src, open(dest, "wb") as out:
                    shutil.copyfileobj(src, out)

skipped = []
for f in index.get("files", []):
    url = (f.get("downloads") or [""])[0]
    m = re.search(r"cdn\.modrinth\.com/data/([^/]+)/versions/([^/]+)/", url)
    if m:
        print(f"Adding {f['path']}...")
        subprocess.run(
            [PACKWIZ, "mr", "add", "--project-id", m.group(1), "--version-id", m.group(2)],
            input="y\ny\ny\n",
            text=True,
        )
    else:
        skipped.append((f["path"], url))

subprocess.run([PACKWIZ, "refresh"])
if skipped:
    print("\nAdd these non-Modrinth files manually:")
    for path, url in skipped:
        print(f" - {path} ({url})")