import json

from django.shortcuts import render

from .storage import validate_photo, save_photo, list_photos


def add_photo(request):
    errors = []
    saved = None
    if request.method == 'POST':
        tags = [t.strip() for t in request.POST.get('tags', '').split(',') if t.strip()]
        try:
            width = int(request.POST.get('width', ''))
        except ValueError:
            width = None
        try:
            height = int(request.POST.get('height', ''))
        except ValueError:
            height = None

        data = {
            'title': request.POST.get('title', ''),
            'url': request.POST.get('url', ''),
            'author': request.POST.get('author', ''),
            'date_taken': request.POST.get('date_taken', ''),
            'width': width,
            'height': height,
            'tags': tags,
        }
        errors = validate_photo(data)
        if not errors:
            saved = save_photo(data)
    return render(request, 'photos/add.html', {'errors': errors, 'saved': saved})


def upload_photo(request):
    errors = []
    saved = None
    if request.method == 'POST':
        uploaded = request.FILES.get('file')
        if uploaded is None:
            errors = ['Файл не выбран']
        elif uploaded.size > 100 * 1024:
            errors = ['Файл слишком большой (максимум 100 КБ)']
        else:
            try:
                data = json.loads(uploaded.read().decode('utf-8'))
            except (UnicodeDecodeError, ValueError):
                errors = ['Файл не является корректным JSON']
            else:
                errors = validate_photo(data)
                if not errors:
                    saved = save_photo(data)
    return render(request, 'photos/upload.html', {'errors': errors, 'saved': saved})


def photo_list(request):
    return render(request, 'photos/list.html', {'photos': list_photos()})
