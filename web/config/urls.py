"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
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
from django.conf import settings
from django.contrib import admin
from django.http import Http404
from django.urls import path
from django.views.defaults import page_not_found
from blog.feeds import LatestPostsFeed
from django.conf.urls.static import static


from blog import views


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('feed/', LatestPostsFeed(), name='feed'),
    path('about/', views.about, name='about'),
    path('privacy/', views.privacy, name='privacy'),
    path('contact/', views.contact, name='contact'),
    path('contact/thanks/', views.contact_thanks, name='contact_thanks'),
    path('<path:path>/', views.page, name='page'),
]

if settings.DEBUG:  # with DEBUG on, Django hides 404.html, so /404/ shows it
    urlpatterns.insert(0, path('404/', page_not_found, {'exception': Http404()}))
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
