from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('create', views.create, name='create'),
    path('list', views.list_session, name='list_session'),
    path('<str:pk>', views.go, name='go'),
]

