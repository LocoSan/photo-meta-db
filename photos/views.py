import json

from django.db import IntegrityError
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import Photo
from .storage import validate_photo, save_photo, list_photos

from django.db.models import Q
from django.http import JsonResponse


def add_photo(request):
    errors = []
    saved = None
    message = None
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
            if request.POST.get('target') == 'db':
                if Photo.objects.filter(url=data['url']).exists():
                    message = 'Такая запись уже есть в базе данных, повторно не добавлена'
                else:
                    try:
                        Photo.objects.create(
                            title=data['title'], url=data['url'], author=data['author'],
                            date_taken=data['date_taken'], width=width, height=height,
                            tags=', '.join(tags),
                        )
                        message = 'Запись добавлена в базу данных'
                    except IntegrityError:
                        message = 'Такая запись уже есть в базе данных, повторно не добавлена'
            else:
                saved = save_photo(data)
                message = f'Сохранено в файл {saved}'
    return render(request, 'photos/add.html', {'errors': errors, 'message': message})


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
    source = request.GET.get('source', 'files')
    if source == 'db':
        photos = Photo.objects.order_by('-id')
    else:
        source = 'files'
        photos = list_photos()
    return render(request, 'photos/list.html', {'source': source, 'photos': photos})

def form_to_data(post):
    tags = [t.strip() for t in post.get('tags', '').split(',') if t.strip()]
    try:
        width = int(post.get('width', ''))
    except ValueError:
        width = None
    try:
        height = int(post.get('height', ''))
    except ValueError:
        height = None
    return {
        'title': post.get('title', ''),
        'url': post.get('url', ''),
        'author': post.get('author', ''),
        'date_taken': post.get('date_taken', ''),
        'width': width,
        'height': height,
        'tags': tags,
    }


def edit_photo(request, pk):
    photo = get_object_or_404(Photo, pk=pk)
    errors = []
    if request.method == 'POST':
        values = request.POST
        data = form_to_data(request.POST)
        errors = validate_photo(data)
        if not errors and Photo.objects.filter(url=data['url']).exclude(pk=pk).exists():
            errors = ['Запись с таким URL уже есть в базе данных']
        if not errors:
            photo.title = data['title']
            photo.url = data['url']
            photo.author = data['author']
            photo.date_taken = data['date_taken']
            photo.width = data['width']
            photo.height = data['height']
            photo.tags = ', '.join(data['tags'])
            photo.save()
            return redirect(reverse('list') + '?source=db')
    else:
        values = {
            'title': photo.title, 'url': photo.url, 'author': photo.author,
            'date_taken': photo.date_taken.strftime('%Y-%m-%d'),
            'width': photo.width, 'height': photo.height, 'tags': photo.tags,
        }
    return render(request, 'photos/edit.html', {'errors': errors, 'values': values})


@require_POST
def delete_photo(request, pk):
    get_object_or_404(Photo, pk=pk).delete()
    return redirect(reverse('list') + '?source=db')

def search_photos(request):
    q = request.GET.get('q', '').strip()
    photos = Photo.objects.order_by('-id')
    if q:
        photos = photos.filter(
            Q(title__icontains=q) | Q(author__icontains=q) |
            Q(url__icontains=q) | Q(tags__icontains=q)
        )
    results = [{
        'id': p.pk,
        'title': p.title,
        'author': p.author,
        'date_taken': p.date_taken.strftime('%Y-%m-%d'),
        'width': p.width,
        'height': p.height,
        'url': p.url,
        'tags': p.tags,
    } for p in photos]
    return JsonResponse({'results': results})