from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .views import CustomLoginView, AdvertisementUpdateView, profile, NewsletterListView, NewsletterCreateView, send_newsletter, custom_logout

urlpatterns = [
    path('', views.AdvertisementListView.as_view(), name='advertisement_list'),
    path('advertisement/<int:pk>/', views.advertisement_detail, name='advertisement_detail'),
    path('advertisement/create/', views.AdvertisementCreateView.as_view(), name='advertisement_create'),
    path('advertisement/<int:pk>/update/', AdvertisementUpdateView.as_view(), name='advertisement_update'),
    path('my-replies/', views.my_replies, name='my_replies'),
    path('reply/<int:pk>/accept/', views.accept_reply, name='accept_reply'),
    path('reply/<int:pk>/delete/', views.delete_reply, name='delete_reply'),

    path('register/', views.register, name='register'),
    path('verify/', views.verify_email, name='verify_email'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='advertisement_list'), name='logout'),
    path('profile/', profile, name='profile'),
    path('my-advertisements/', views.my_advertisements, name='my_advertisements'),
    path('newsletters/', NewsletterListView.as_view(), name='newsletter_list'),
    path('newsletters/create/', NewsletterCreateView.as_view(), name='newsletter_create'),
    path('newsletters/send/<int:pk>/', send_newsletter, name='send_newsletter'),
]