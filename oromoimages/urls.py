"""oroimages URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/dev/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.urls import path, include
from  . import settings
from django.contrib.staticfiles.urls import static
from  imagestock.views import ads_text,ssl_file
urlpatterns = [
    path('admin/', admin.site.urls),
    path('',include('imagestock.urls')),
    path('account/',include('account.urls')),
    path('oauth/', include('social_django.urls', namespace='social')),
    path('ads.txt',ads_text),
    path('.well-known/pki-validation/5535647B09160FF98667179A87F20F56.txt',ssl_file),
]

urlpatterns+=staticfiles_urlpatterns()
urlpatterns+=static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)

handler404 = 'imagestock.views.handler404'
handler500 = 'imagestock.views.handler500'
# handler500 = 'mysite.views.my_custom_error_view'
# handler403 = 'mysite.views.my_custom_permission_denied_view'
# handler400 = 'mysite.views.my_custom_bad_request_view'