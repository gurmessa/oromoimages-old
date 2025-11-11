from django.apps import AppConfig

from watson import search as watson_search

class ImagestockConfig(AppConfig):
    name = 'imagestock'


    def ready(self):
        image_model = self.get_model("Image")
        watson_search.register(image_model,fields=("name","nameAfaanOromoo","mytags"))

