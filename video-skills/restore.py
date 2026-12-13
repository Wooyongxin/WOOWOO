"""Restore five video skills from upstream GitHub archives. Requires Python 3.12+.
Run with python3 restore.py. Existing skills are skipped. No API credentials included.
"""
import pathlib, urllib.request, tarfile, tempfile, shutil, os
sources = [
    ('heygen-com/hyperframes', '4f87ec8934dd37a9074277fa082cb7dc18d31949', 'skills/hyperframes'),
    ('OpenMontageInc/OpenMontage', '816c0f8aa4ab23ca1b0363282592a6441a1efd28', ''),
    ('hypit-ai/hypit', '11ddf34c5a5f20cc17e82e9277fc879d2c371fd3', 'skills/hypit'),
    ('Vincentwei1021/video-shotcraft', '904cc60a5948149c203b9368ac9e162433e880f4', ''),
    ('lemomo-ai/lemo-opuscar', '439b98af08b04400f8fd8a8dd19cd773c0c96532', 'plugin/skills/lemo-opuscar'),
]
entry = "---\nname: openmontage\ndescription: Use when the user requests OpenMontage for video planning, storyboarding, editing or rendering. Supports OpenMontage 视频制作、分镜、剪辑与渲染。\n---\n\nUse the bundled project in .project relative to this file. Read .project/CODEX.md and .project/AGENT_GUIDE.md, then consult .project/skills/INDEX.md for relevant workflows. Work in a project copy in the user's workspace. Check dependencies before rendering. Ask before incurring paid API charges. Never include credentials in outputs or repositories.\n"

root = pathlib.Path(os.getenv("CODEX_HOME", pathlib.Path.home()/".codex"))/"skills"
root.mkdir(parents=True, exist_ok=True)
for repo, sha, path in sources:
    name = repo.split("/")[1].lower()
    if (root/name).exists():
        print("Already present", name)
        continue
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        folder = pathlib.Path(tmp)/"installed"
        folder.mkdir()
        base = folder
        if name == "openmontage":
            (folder/"SKILL.md").write_text(entry)
            base = folder/".project"
        url = f"https://codeload.github.com/{repo}/tar.gz/{sha}"
        with urllib.request.urlopen(url, timeout=180) as stream, tarfile.open(fileobj=stream, mode="r|gz") as archive:
            for item in archive:
                if not item.isfile():
                    continue
                rel = pathlib.PurePosixPath(*pathlib.PurePosixPath(item.name).parts[1:])
                if not rel.is_relative_to(path) or ".." in rel.parts:
                    continue
                if name == "openmontage" and rel.parts[0] in {".claude",".codex",".cursor",".github"}:
                    continue
                item.name = str(rel.relative_to(path))
                archive.extract(item, base, filter="data")
        if not (folder/"SKILL.md").is_file() or not (base/("CODEX.md" if name=="openmontage" else "SKILL.md")).is_file():
            raise ValueError(repo)
        folder.rename(root/name)
        print("Installed", name)
