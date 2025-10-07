from django.contrib import admin
from django.urls import path , include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.staticfiles.urls import staticfiles_urlpatterns

urlpatterns = [
    path('admin/', admin.site.urls),
    path('' , include('core.urls', namespace='core')),
    path('compte/', include('accounts.urls' , namespace='accounts')),
    path('tableau-de-bord/', include('dashboard.urls', namespace='dashboard')),
    path('abonnements/', include('subscriptions.urls', namespace='subscriptions')),
    path('epreuves/', include('epreuves.urls', namespace='epreuves')),
    
]

# Pour servir les fichiers médias en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


urlpatterns += staticfiles_urlpatterns()