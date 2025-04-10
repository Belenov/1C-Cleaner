import os
import shutil
import psutil
from pathlib import Path

def clear_1c_cache():
    paths = [
        os.path.join(os.environ['APPDATA'], '1C'),
        os.path.join(os.environ['LOCALAPPDATA'], '1C'),
    ]

    versions = ['1Cv8', '1Cv82', '1cv8']

    for proc in psutil.process_iter():
        if '1cv8' in proc.name().lower():
            print("Обнаружены запущенные процессы 1С! Завершите их перед очисткой.")
            return

    deleted = []
    for base_path in paths:
        for version in versions:
            target_dir = Path(base_path) / version
            if target_dir.exists():
                for item in target_dir.glob('*'):
                    if item.is_dir() and len(item.name) == 36 and item.name.count('-') == 4:
                        shutil.rmtree(item, ignore_errors=True)
                        deleted.append(str(item))

    if deleted:
        print(f"Удалено {len(deleted)} объектов:\n" + "\n".join(deleted))
    else:
        print("Кэш 1С не найден")

if __name__ == "__main__":
    clear_1c_cache()
    input("Нажмите Enter для выхода...")
