from django.contrib import admin
from django import forms
from django.contrib.sites.models import Site

from  .models import Photographer,Admin,Category,User,Image
# Register your models here.



class ImageAdmin(admin.ModelAdmin):
    list_display = ('name','nameAfaanOromoo','slug','viewCount','downloadCount',
                    'publish','tag_list','status','uploadedBy')
    search_fields = ('name','nameAfaanOromoo')
    list_filter = ('publish',)
    ordering = ('publish','status','downloadCount','viewCount','status')
    raw_id_fields = ('uploadedBy',)
    exclude = ('downloadCount','viewCount','tags')

    def get_queryset(self, request):
        return super(ImageAdmin,self).get_queryset(request).prefetch_related('tags')

    def tag_list(self,obj):
        return u", ".join(o.name for o in obj.tags.all())



admin.site.register(Admin)
admin.site.register(User)
admin.site.register(Photographer)
#admin.site.register(Category)
admin.site.register(Image,ImageAdmin)
