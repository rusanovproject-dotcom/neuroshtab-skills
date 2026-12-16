"""Project-local installation of Reshala and its pinned upstream skills. Python 3.9+."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile, BadZipFile

HOME_REPO = "rusanovproject-dotcom/neuroshtab-skills"
CORE = ("reshala", "reshala-root-cause-analysis")
OLD = "b9586776f90af38964042a3d32daecc41a4fedec2c1e76640f17f225eda1a852"
# Unmodified GitHub release 8f60435. User changes must stop automatic replacement.
PREVIOUS_LOCK = "83486a6ba7d8915a34a4925c901b82809656b85e68e9541e079706eade84b766"
POLICY = b"policy:\n  allow_implicit_invocation: false\n"
META = "agents/openai.yaml"
RECEIPT = ".reshala-source"
MAX_SIZE = 40 * 1024 * 1024


def sha(data):
    return hashlib.sha256(data).hexdigest()


def archive(repo, revision):
    url = f"https://codeload.github.com/{repo}/zip/{revision}"
    try:
        with urlopen(url, timeout=35) as response:
            raw = response.read(MAX_SIZE + 1)
        if len(raw) > MAX_SIZE:
            raise ValueError("слишком большой архив")
        return ZipFile(io.BytesIO(raw))
    except (OSError, ValueError, BadZipFile) as error:
        raise ValueError(f"Не удалось получить {url} — {error}") from error


def read_core(read):
    manifest = read("reshala/core-lock.json")
    files = json.loads(manifest)
    result = {}
    for folder in CORE:
        result[folder] = {}
        for name, digest in files[folder].items():
            path = folder + "/" + safe_name(name)
            data = read(path)
            if sha(data) != digest:
                raise ValueError(f"Файл не совпадает с версией НейроШтаба — {path}")
            result[folder][name] = data
    result["reshala"]["core-lock.json"] = manifest
    return result


def local_payload():
    """Use a checkout, an installed copy, or the GitHub bootstrap."""
    script = globals().get("__file__", "<stdin>")
    location = Path(script).resolve().parent
    if script != "<stdin>" and location.name == "reshala" and (
            (location/"core-lock.json").is_file() or location.parent.name == "skills"):
        def read(path):
            file = location.parent / path
            if file.resolve() != file:
                raise ValueError("Ссылка вместо файла " + path)
            return file.read_bytes()
        return read_core(read)
    with archive(HOME_REPO, "main") as z:
        prefix = z.namelist()[0].split("/")[0] + "/skills/"
        return read_core(lambda path: z.read(prefix + path))


def safe_name(name):
    path = PurePosixPath(name)
    if not name or path.is_absolute() or ".." in path.parts or "\\" in name or ":" in name:
        raise ValueError("Недопустимый путь " + name)
    return name


def expected(groups, own):
    result = {n: {p: sha(data) for p, data in files.items()} for n, files in own.items()}
    for repo, group in groups.items():
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo) or not re.fullmatch("[a-f0-9]{40}", group["commit"]):
            raise ValueError("Некорректный источник " + repo)
        for name, spec in group["skills"].items():
            if name in result or not re.fullmatch("[a-z0-9-]+", name):
                raise ValueError("Некорректный навык " + name)
            result[name] = {
                **spec["files"], "LICENSE": group["license_sha256"],
                META: spec["codex_metadata_sha256"],
                RECEIPT: sha((repo+"@"+group["commit"]+"\n").encode()),
            }
    if len(result) != 15 or any("SKILL.md" not in paths for paths in result.values()):
        raise ValueError("Неполный список навыков")
    for paths in result.values():
        for path in paths:
            safe_name(path)
    return result


def matches_header(text, name):
    header = re.match(rb"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)",text,re.S)
    if not header:
        return False
    fields = header.group(1)
    return (re.search(rb"""(?m)^name:[ \t]*['"]?"""+name.encode()+rb"""['"]?[ \t]*\r?$""", fields)
            and re.search(rb"""(?m)^description:[ \t]*[^ "'\r\n\t]|^description:[ \t]*["'][^"'\r\n]+""",fields))


def state(target, hashes):
    if target.is_symlink():
        return "conflict"
    if not target.exists():
        return "new"
    skill = target / "SKILL.md"
    if not skill.is_file() or skill.is_symlink():
        return "conflict"
    text = skill.read_bytes()
    if target.name == "reshala" and sha(text) == OLD:
        return "legacy"
    lock = target / "core-lock.json"
    if target.name == "reshala" and not lock.is_symlink() and lock.is_file():
        data = lock.read_bytes()
        if sha(data) == PREVIOUS_LOCK and hashes.get(lock.name) != PREVIOUS_LOCK:
            for rel, digest in json.loads(data)["reshala"].items():
                item = target / safe_name(rel)
                if item.resolve() != item or not item.is_file() or sha(item.read_bytes()) != digest:
                    return "conflict"
            return "legacy"
    for path, digest in hashes.items():
        p = target / path
        if p.resolve() != p or not p.is_file() or sha(p.read_bytes()) != digest:
            if target.name not in CORE and not (target/RECEIPT).exists() and matches_header(text, target.name):
                return "user"
            return "conflict"
    return "same"


def fetch(repo, spec, needed):
    commit = spec["commit"]
    base = repo.split("/")[1] + "-" + commit + "/"
    result = {}
    with archive(repo, commit) as z:
        license_data = z.read(base + "LICENSE")
        for name, skill in spec["skills"].items():
            if name not in needed:
                continue
            prefix = base + skill["path"] + "/"
            files = {p: z.read(prefix + p) for p in skill["files"]}
            for path, data in files.items():
                if sha(data) != skill["files"][path]:
                    raise ValueError(f"Изменён источник {repo}/{name}/{path}")
            metadata = files.get(META, b"")
            files[META] = metadata if b"policy:" in metadata else metadata + POLICY
            files[RECEIPT] = (repo+"@"+commit+"\n").encode()
            files["LICENSE"] = license_data
            result[name] = files
    return result


def write_pending(skills, states, files, hashes):
    skills.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=skills, prefix=".install-reshala-") as folder:
        stage = Path(folder)
        for name, contents in files.items():
            for path, data in contents.items():
                if sha(data) != hashes[name][path]:
                    raise ValueError(f"Контрольная сумма не совпала для {name}/{path}")
                dst = stage / name / path
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(data)
                if path.endswith(".sh"):
                    dst.chmod(0o755)
            if state(stage / name, hashes[name]) != "same":
                raise ValueError("Неполная загрузка " + name)
        for name in sorted(files, key=lambda n: n == "reshala"):
            dst = skills / name
            backup = None
            if states[name] == "legacy" and state(dst, hashes[name]) == "legacy":
                backup = Path(tempfile.mkdtemp(dir=skills.parent, prefix="reshala-backup-")) / name
                dst.rename(backup)
                print("Сохранена предыдущая версия", backup)
            try:
                if os.path.lexists(dst):
                    raise ValueError("Папка изменилась во время установки " + str(dst))
                (stage / name).rename(dst)
            except BaseException:
                if backup and not os.path.lexists(dst):
                    backup.rename(dst)
                raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--plan", action="store_true", help="Только показать состав")
    mode.add_argument("--check", action="store_true", help="Только проверить установку")
    args = parser.parse_args()
    skills = Path.cwd() / ".agents" / "skills"
    if skills.parent.is_symlink() or skills.is_symlink():
        raise ValueError("Выберите проект без ссылок в пути .agents/skills")
    own = local_payload()
    groups = json.loads(own["reshala"]["dependencies.json"])
    hashes = expected(groups, own)
    states = {n: state(skills / n, h) for n, h in hashes.items()}
    labels = {"new": "отсутствует" if args.check else "установить", "user": "своя версия, сохранить",
              "legacy": "предыдущая версия, обновить с резервной копией",
              "conflict": "конфликт, не трогаю", "same": "уже есть"}
    print("Решала · 15 навыков ·", skills)
    for title, names in [(HOME_REPO, CORE)] + [(r+" @ "+g["commit"][:10],g["skills"]) for r,g in groups.items()]:
        print("\n"+title)
        for n in names:
            print("  ",n,"—",labels[states[n]])
    print("\nНастройки других проектов не меняются. Скрипты авторов при установке не запускаются.",flush=True)
    if args.plan:
        return
    for n, status in states.items():
        if status == "conflict":
            raise ValueError(f"Проверьте папку {skills/n}. Существующие файлы сохранены.")
    needed = {n for n,s in states.items() if s in ("new","legacy")}
    if args.check and needed:
        raise ValueError("Требуют установки или обновления — " + ", ".join(sorted(needed)))
    if needed:
        files = {n: own[n] for n in CORE if n in needed}
        with ThreadPoolExecutor(max_workers=4) as pool:
            futures = {r:pool.submit(fetch,r,g,needed) for r,g in groups.items() if needed.intersection(g["skills"])}
            for repo, task in futures.items():
                downloaded = task.result()
                files.update(downloaded)
                print("Получено из",repo,"—",", ".join(downloaded),flush=True)
        write_pending(skills,states,files,hashes)
    for n,h in hashes.items():
        if state(skills/n,h) != ("user" if states[n]=="user" else "same"):
            raise ValueError("Не прошла итоговая проверка " + n)
    counts=list(states.values())
    print(f"\nДоступно 15/15 · Добавлено {counts.count('new')} · Уже было {counts.count('same')} · Обновлено {counts.count('legacy')} · Своих версий {counts.count('user')}")
    print("Проверено авторских комплектов по контрольным суммам",13-counts.count("user"),"из 13")
    if "user" in counts:
        print("У собственных версий проверено имя. Совместимость и полнота требуют отдельной проверки.")
    print("Новый чат в этой папке → $reshala Разбери учебную воронку и покажи маршрут.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, BadZipFile) as error:
        sys.exit("Установка остановлена. " + str(error))
