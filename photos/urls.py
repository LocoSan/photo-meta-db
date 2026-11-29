from django.urls import path

from . import views

urlpatterns = [
    path('', views.photo_list, name='list'),
    path('add/', views.add_photo, name='add'),
    path('upload/', views.upload_photo, name='upload'),
]