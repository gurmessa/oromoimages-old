from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from imagestock.models import Image, User


class ImageSitemap(Sitemap):
    changefreq = 'daily'
    priority = 0.9
    protocol = 'https'

    def items(self):
        return Image.published.all()

    def lastmod(self,obj):
        return obj.publish

    def location(self, item):
        return reverse('imagestock:view-image', kwargs={'slug': item.slug})

