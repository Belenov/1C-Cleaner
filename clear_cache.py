import os
import re
import shutil
from pathlib import Path

import psutil

# Cache folders of 1C:Enterprise are named by GUID, e.g. 1b2c3d4e-....
GUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.IGNORECASE)


def is_1c_running():
    for proc in psutil.process_iter(["name"]):
        # name is None when the process is not accessible
        if "1cv8" in (proc.info["name"] or "").lower():
            return True
    return False


def cache_dirs():
    """Unique 1Cv8/1Cv82 folders in APPDATA and LOCALAPPDATA."""
    seen = set()
    for env in ("APPDATA", "LOCALAPPDATA"):
        base = os.environ.get(env)
        if not base:
            continue
        for version in ("1Cv8", "1Cv82"):
            path = Path(base) / "1C" / version
            # Windows paths are case-insensitive, do not scan the same folder twice
            key = os.path.normcase(str(path))
            if path.is_dir() and key not in seen:
                seen.add(key)
                yield path


def clear_1c_cache():
    if is_1c_running():
        print("Обнаружены запущенные процессы 1С! Завершите их перед очисткой.")
        return

    deleted, failed = [], []
    for target_dir in cache_dirs():
        for item in target_dir.iterdir():
            if item.is_dir() and GUID.match(item.name):
                shutil.rmtree(item, ignore_errors=True)
                (failed if item.exists() else deleted).append(str(item))

    if deleted:
        print(f"Удалено папок кэша: {len(deleted)}\n" + "\n".join(deleted))
    if failed:
        print(f"Не удалось удалить (файлы заняты?): {len(failed)}\n" + "\n".join(failed))
    if not deleted and not failed:
        print("Кэш 1С не найден")


if __name__ == "__main__":
    clear_1c_cache()
    input("Нажмите Enter для выхода...")
