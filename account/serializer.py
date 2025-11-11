from django.db.migrations import serializer
from django.shortcuts import get_object_or_404
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from imagestock.models import Image, Photographer
from rest_framework import status
from rest_framework.response import Response

from oromoimages.settings import TOKEN


class ImageSerializer(serializers.ModelSerializer):
    tags_list = serializers.CharField(write_only=True)
    telegram_username = serializers.CharField(write_only=True)
    name = serializers.CharField(required=False)
    nameAfaanOromoo = serializers.CharField(required=False)
    imageurl = serializers.ImageField()

    class Meta:
        model = Image
        read_only_fields = ('posted_on','status','slug')
        fields = ('name','nameAfaanOromoo','tags_list','telegram_username','imageurl','slug')

    #def validate_name(self, value):
        # if self.name == "":
     #   raise serializers.ValidationError("Name empty")
        # return value

    def create(self, validated_data):
        #HTTP_X_FORWARDED_FOR       REMOTE_ADDR

        request = self.context.get("request")

        if request.META['HTTP_TOKEN'] == TOKEN and request.META['HTTP_USER_AGENT'] == 'python-requests/2.18.4':
            p = get_object_or_404(Photographer, telegram_username='@'+validated_data['telegram_username'])

            tags_list = validated_data['tags_list']
            tags = tags_list.split(',')
            del validated_data['tags_list']
            del validated_data['telegram_username']


            image = Image(**validated_data)

            image.uploadedBy = p
            if p.is_approved:
                image.status = 'published'
            image.image = request.FILES['imageurl']

            image.save()

            for tag in tags:
                image.tags.add(tag.strip())
            image.save()
            image.update_tags()
            return image



