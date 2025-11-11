from django.urls import path, include
from django.contrib.sitemaps.views import sitemap


from imagestock.sitemaps import ImageSitemap
from .views import *

app_name = 'imagestock'

sitemaps = {
    'images':ImageSitemap
}

urlpatterns = [
    path('image/sitemap-image.xml', sitemap,
         {'sitemaps': sitemaps, 'template_name': 'imagestock/sitemap-template.html'},
         name='django.contrib.sitemaps.views.sitemap'),

    path('',home_page,name='home'),
    path('image/<str:slug>',view_image_page,name='view-image'),
    path('download/<str:slug>', download_image, name='download'),
    path('category/<str:category>',image_category,name='category'),
    path('collection/<str:collection>',image_category,name='collection'),
    path('photographer/<str:username>', image_category, name='photographer'),
    path('type/<str:type>',image_category,name='type'),
    path('tag/<str:tag>',image_category,name='tag'),
    path('search',search_page,name='search'),
    #path('autocomplete',autocomplete, name='autocomplete'),
    path('like',image_like,name='like'),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps},
         name='django.contrib.sitemaps.views.sitemap'),


]





