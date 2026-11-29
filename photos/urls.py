from django.urls import path

from . import views

urlpatterns = [
    path('', views.photo_list, name='list'),
    path('add/', views.add_photo, name='add'),
    path('upload/', views.upload_photo, name='upload'),
    path('edit/<int:pk>/', views.edit_photo, name='edit'),
    path('delete/<int:pk>/', views.delete_photo, name='delete'),
    path('search/', views.search_photos, name='search'),
]