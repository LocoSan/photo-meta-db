import json
import uuid
from datetime import date

from django.conf import settings

PHOTOS_DIR = settings.BASE_DIR / 'photo_files'


def validate_photo(data):
    """Возвращает список ошибок. Пустой список = данные валидны."""
    if not isinstance(data, dict):
        return ['Файл должен содержать один JSON-объект']

    errors = []

    for field in ('title', 'url', 'author'):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f'Поле "{field}" обязательно и должно быть строкой')

    url = data.get('url')
    if isinstance(url, str) and url.strip() and not url.startswith(('http://', 'https://')):
        errors.append('Поле "url" должно начинаться с http:// или https://')

    try:
        date.fromisoformat(data.get('date_taken'))
    except (TypeError, ValueError):
        errors.append('Поле "date_taken" должно быть датой в формате ГГГГ-ММ-ДД')

    for field in ('width', 'height'):
        value = data.get(field)
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            errors.append(f'Поле "{field}" должно быть целым положительным числом')

    tags = data.get('tags')
    if not isinstance(tags, list) or not all(isinstance(t, str) for t in tags):
        errors.append('Поле "tags" должно быть списком строк')

    return errors


def save_photo(data):
    """Сохраняет словарь в JSON-файл со сгенерированным именем, возвращает имя."""
    PHOTOS_DIR.mkdir(exist_ok=True)
    name = uuid.uuid4().hex + '.json'
    with open(PHOTOS_DIR / name, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return name


def list_photos():
    """Читает все .json из папки. Если папки или файлов нет, вернёт пустой список."""
    if not PHOTOS_DIR.exists():
        return []
    result = []
    for path in sorted(PHOTOS_DIR.glob('*.json')):
        try:
            with open(path, encoding='utf-8') as f:
                result.append({'file': path.name, 'data': json.load(f)})
        except (OSError, ValueError):
            continue
    return result