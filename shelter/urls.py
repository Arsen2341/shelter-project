from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('animals/', views.animal_list, name='animal_list'),
    path('animals/<int:pk>/', views.animal_detail, name='animal_detail'),
    path('animals/<int:pk>/adopt/', views.adoption_create, name='adoption_create'),
    path('my-requests/', views.my_requests, name='my_requests'),
    path('volunteer/', views.volunteer_create, name='volunteer_create'),
    path('news/', views.news_list, name='news_list'),
    path('news/<int:pk>/', views.news_detail, name='news_detail'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('reports/animals/', views.report_animals, name='report_animals'),
    path('reports/requests/', views.report_requests, name='report_requests'),
]
