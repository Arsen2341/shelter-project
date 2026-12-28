from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = 'Притулок для тварин — адміністрування'
admin.site.site_title = 'Притулок'
admin.site.index_title = 'Керування даними'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('shelter.urls')),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
