
import os
import shutil
from pathlib import Path

import django


# ==========================================
# 01. DJANGO INITIALIZATION
# ==========================================

os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    'itproger.settings'
)

django.setup()

from django.conf import settings
from django.contrib.staticfiles.finders import get_finders


# ==========================================
# 02. STATIC FILES COLLECTION
# ==========================================

static_root = Path(settings.STATIC_ROOT)

# Очищаем старую папку перед сборкой.
if static_root.exists():
    shutil.rmtree(static_root)

static_root.mkdir(parents=True, exist_ok=True)

copied_files = 0
seen_files = set()

# Получаем файлы из всех источников Django.
for finder in get_finders():
    for relative_path, source_storage in finder.list(ignore_patterns=[]):

        normalized_path = relative_path.replace('\\', '/')

        # Пропускаем дубликаты.
        if normalized_path in seen_files:
            continue

        source_path = source_storage.path(relative_path)
        destination_path = static_root / normalized_path

        destination_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        shutil.copy2(source_path, destination_path)

        seen_files.add(normalized_path)
        copied_files += 1


# ==========================================
# 03. RESULT
# ==========================================

print('=' * 40)
print('NOIR STATIC FILES BUILD')
print('=' * 40)
print(f'Copied files: {copied_files}')
print(f'Static directory: {static_root}')
print('Static files build completed!')
