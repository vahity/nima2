from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

app_name = 'media_portal'

urlpatterns = [
    path('', views.home, name='home'),
    path('content/<slug:slug>/', views.content_detail, name='content_detail'),
    path('favorites/', views.favorites, name='favorites'),
    path('subscribe/', views.subscribe, name='subscribe'),
    path('profile/', views.profile, name='profile'),
    path('login/', auth_views.LoginView.as_view(template_name='media_portal/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
]
