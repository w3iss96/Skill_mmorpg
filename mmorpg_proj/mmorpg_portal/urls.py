from django.contrib import admin
from django.urls import path, include
from django.contrib.flatpages import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('myapp.urls')),
    path('pages/', include('django.contrib.flatpages.urls')),
    path('about/', views.flatpage, {'url': '/about/'}, name='about'),
    path('rules/', views.flatpage, {'url': '/rules/'}, name='rules'),
    path('contacts/', views.flatpage, {'url': '/contacts/'}, name='contacts'),
    path('ckeditor/', include('ckeditor_uploader.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)