from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from mainapp.views import login_view, logout_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('ckeditor/', include('ckeditor_uploader.urls')),
    path('', include('mainapp.urls')),
    path('news/', include ('news.urls')),
    path('calendar/', include('events.urls')),
    path('datahub/', include('datahub.urls')),
    path('documents/', include('documents.urls')),
    path('summernote/', include('django_summernote.urls')),

      # Authentication URLs
    path('mainapp/login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login_view'),
    path('mainapp/logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout_view'),
    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

