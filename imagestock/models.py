import datetime

import os

import PIL
from datetime import datetime
from PIL import ImageDraw, ImageFont

from django.contrib.auth.models import AbstractUser
from django.core.files.base import ContentFile, File
from django.db import models
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404

from django.utils import timezone
from django.utils.text import slugify
from io import BytesIO
from sorl.thumbnail import ImageField
from taggit.managers import TaggableManager
from cloudinary.models import CloudinaryField

#account models
from oromoimages import settings


class User(AbstractUser):
    is_photographer=models.BooleanField(default=False)
    def profile_pic(self):
        try:
            return Photographer.objects.get(user=self).profile_photo

        except :
            return None

    def photographer(self):
        photographer=get_object_or_404(Photographer,pk=self.pk)
        return photographer

    def __str__(self):
        return self.email+"  "+ self.username
'''
    class Meta(object):
        unique_together = ('email',)
'''


class Admin(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)


class Photographer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_photo = models.ImageField(upload_to= 'users/%Y/%m/%d',blank= True)
    #telegram_id = models.IntegerField(default= 0, blank= True, null=True)
    telegram_username = models.TextField(max_length=100, null=True)
    is_approved = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username

    def get_total_download(self):
        return sum(Image.published.filter(uploadedBy=self.id).values_list('downloadCount', flat=True))

    def get_total_views(self):
        return sum(Image.published.filter(uploadedBy=self.id).values_list('viewCount', flat=True))

    def get_total_images(self):
        return Image.published.filter(uploadedBy=self.id).count()

    def get_total_likes(self):
        return sum(Image.published.filter(uploadedBy=self.id).annotate(like_count=Count('users_like'))
                   .values_list('like_count', flat=True))


    def top_tags(self):
        images = Image.published.filter(uploadedBy=self.pk)

        tags = []
        top_tags=[]

        top_tags_list = Image.tags.most_common()[:10]
        for tag in top_tags_list:
            top_tags.append(tag.name)

        for image in images:
            tags_list = image.tags.all().distinct()
            for tag in tags_list:
                tags.append(tag.name)

        return set(top_tags).intersection(tags)#list(set(top_tags) & set(tags))

'''
class Category(models.Model):
    name = models.TextField()
    added_by = models.ForeignKey(User ,on_delete=models.CASCADE)
    def __str__(self):
        return self.name

    class Meta:
        ordering=('name',)
'''


class PublishedManager(models.Manager):
    def get_queryset(self):
        return super(PublishedManager,self).get_queryset().filter(status='published')


class UnPublishedManager(models.Manager):
    def get_queryset(self):
        return super(UnPublishedManager,self).get_queryset().filter(status='draft')


class DeletedManager(models.Manager):
    def get_queryset(self):
        return super(DeletedManager,self).get_queryset().filter(status='deleted')


class AllManager(models.Manager):
    def get_queryset(self):
        return super(AllManager,self).get_queryset()


class Image(models.Model):
    STATUS = (
        ('published','Published'),
        ('draft','Draft'),
        ('deleted','Deleted')
    )

    image = CloudinaryField('image', blank=True, null=True)
    imageurl = models.ImageField(upload_to="media", blank=True, null=True) #/%Y/%m/%d
    modified_image = models.ImageField(upload_to="modified", blank=True, null=True)
    name = models.TextField(max_length=250 ,)
    nameAfaanOromoo = models.TextField(max_length=250)
    slug = models.SlugField(max_length=250,unique=True)
    viewCount = models.IntegerField(default=0)
    downloadCount = models.IntegerField(default=0)
    uploadedBy = models.ForeignKey(Photographer,on_delete=models.CASCADE)

    #category = models.ForeignKey(Category,on_delete=models.CASCADE,blank=True)
    publish = models.DateTimeField(default=timezone.now)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    status = models.TextField(choices=STATUS,default='draft')
    users_like = models.ManyToManyField(User,related_name='images_liked',blank=True)
    tags = TaggableManager()
    mytags = models.CharField(max_length = 400 ,default="")


    #objects=models.Manager()
    published = PublishedManager()
    unpublished = UnPublishedManager()
    all = AllManager()
    deleted = DeletedManager()

    def save(self,*args,**kwargs):
        if not self.slug:
            strtime = datetime.today().__str__()
            self.slug = slugify(self.name+"-"+strtime)

        super(Image, self).save(*args, **kwargs)

    def update_slug(self):
        strtime = datetime.today().__str__()

        if self.name:
            self.slug = slugify(self.name + "-" + strtime)
        else:
            self.slug = slugify(self.nameAfaanOromoo + "-" + strtime)
        self.save()

    # increase view count
    def viewed(self):
        self.viewCount = self.viewCount + 1
        self.save()

    def format(self):
        return PIL.Image.open(self.imageurl).format

    def resolution(self):
        width, height = PIL.Image.open(self.imageurl).size
        return width.__str__() + "*" + height.__str__()

    """ Informative name for model """
    def __unicode__(self):
        try:
            public_id = self.image.public_id
        except AttributeError:
            public_id = ''
            return "Photo <%s:%s>" % (self.name, public_id)


    def get_my_tag(self):
        return u", ".join(t.name for t in self.tags.all())

    def set_tags(self):
        self.mytags =  self.get_my_tag()

    def update_tags(self):
        self.mytags = self.get_my_tag()
        self.save()

    def __str__(self):
        return self.name

    class Meta:
        ordering =('-publish',)

    def unpublish_image(self):
        self.status = 'draft'
        self.save()

    def delete_image(self):
        self.status = 'deleted'
        self.save()
    def publish_image(self):
        self.status = 'published'
        self.save()

    def get_tags(self):
        tags = self.tags.values_list('name', flat=True)
        tags_list = []
        for tag in tags:
            tags_list.append(tag)

            return tags_list

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('imagestock:view-image', args=[str(self.id)])


    def resize_image(self):
        # we are opening image with Pillow
        img = Image.open(self.imageurl)

        # img.size is tuple with values (width, height)
        # we check if the image needs to resize
        if img.size[0] > 100 or img.size[1] > 100:
            # resizing to 100x100
            # you can do anything else with the image here
            # check out https://pillow.readthedocs.io/en/latest/handbook/tutorial.html
            img = img.resize((100, 100))

            # saving to original place
            # instance.image.name is in %Y/%m/%d/<name> format
            img.save(os.path.join(settings.MEDIA_ROOT, self.imageurl.name))

    def duplicate(self):
        new_file =self.imageurl
        self.modified_image = File(new_file,new_file.name)
        self.save()
    """
    def edit_image(self):
        if self.modified_image:
            pass
        else:
            self.duplicate()
            self.watermark()
    """

    def draw(self):
        im = PIL.Image.open(self.imageurl)

        draw = ImageDraw.Draw(im)
        draw.line((0, 0) + im.size, fill=128)
        draw.line((0, im.size[1], im.size[0], 0), fill=128)
        del draw

        im.save(os.path.join(settings.MEDIA_ROOT, 'pil_draw.png'))

        return os.path.join(settings.MEDIA_ROOT, 'pil_draw.png')
    def _watermark(self):
        image = PIL.Image.open(self.modified_image)
        width,height =image.size

        draw=ImageDraw.Draw(image)
        text="Oromoimages.com"

        #font = PIL.ImageFont.truetype('Pillow/Tests/fonts/FreeMono.ttf', 40)
        font = PIL.ImageFont.truetype('arial.ttf',  35)
        textwidth,textheight = draw.textsize(text,font)

        margin = 15
        x = width -textwidth - margin
        y = height -textheight -margin
        #x=width/2 -(textwidth/2)
        #y=height/2

        draw.line(((x - 7, y-4), (x - 7, y + textheight + 7), (x + textwidth + 7, y + textheight + 7),
                   (x + textwidth + 7, y-4), (x - 7, y-4)), fill="black")

        draw.line(((x - 5, y-2), (x - 5, y + textheight + 5), (x + textwidth + 5, y + textheight + 5),
                   (x + textwidth + 5, y-2), (x - 5, y-2)), fill="red")
        draw.line(((x-3,y),(x-3,y+textheight+3),(x+textwidth+3,y+textheight+3),(x+textwidth+3,y),(x-3,y)),fill="white")
        draw.text((x,y),text,font=font)

        image.save(os.path.join(settings.MEDIA_ROOT, self.modified_image.name))

    def draw_with_opacity(self):
        # get an image
        base = PIL.Image.open(self.modified_image).convert('RGBA')

        # make a blank image for the text, initialized to transparent text color
        txt = PIL.Image.new('RGBA', base.size, (255, 255, 255, 0))

        # get a font
        fnt = PIL.ImageFont.truetype('Pillow/Tests/fonts/FreeMono.ttf', 10)
        # get a drawing context
        d = PIL.ImageDraw.Draw(txt)

        # draw text, half opacity
        d.text((10, 10), "Hello", font=fnt, fill=(255, 255, 255, 128))
        # draw text, full opacity
        d.text((10, 60), "World", font=fnt, fill=(255, 255, 255, 255))

        d.line((0, 0) + base.size, fill=(255, 255, 255, 255))
        d.line((0, base.size[1], base.size[0], 0), fill=(255, 255, 255, 128) )

        out = PIL.Image.alpha_composite(base, txt)

        out.save(os.path.join(settings.MEDIA_ROOT, self.modified_image.name))

        return os.path.join(settings.MEDIA_ROOT, 'pil_opacity.png')



    def draw_watermark(self):
        self.duplicate()
        image = PIL.Image.open(self.modified_image)
        width, height = image.size

        draw = ImageDraw.Draw(image)
        text = "Oromoimages.com"

        # font = PIL.ImageFont.truetype('Pillow/Tests/fonts/FreeMono.ttf', 40)
        #font = PIL.ImageFont.truetype('arial.ttf', 25)
        font = PIL.ImageFont.truetype('/usr/local/share/fonts/ms_fonts/arial.ttf', 25)
        # font = PIL.ImageFont.truetype(self._font_as_bytes(), 25)
        textwidth, textheight = draw.textsize(text, font)

        margin = 30
        x = width - textwidth
        y = height - textheight - margin
        # x=width/2 -(textwidth/2)
        # y=height/2

        draw.rectangle((x - 9, y - 6,x + textwidth + 9, y + textheight + 9),fill="black")
        draw.rectangle((x - 5, y - 2, x + textwidth + 9, y + textheight + 5), fill="red")
        draw.rectangle((x - 1, y + 2, x + textwidth + 9, y + textheight + 1), fill="white")

        draw.text((x, y), text, font=font ,fill="black")


        image.save(os.path.join(settings.MEDIA_ROOT, self.modified_image.name))

    def _font_as_bytes(self):
        FONT_PATH = 'https://raw.githubusercontent.com/JotJunior/PHP-Boleto-ZF2/master/public/assets/fonts/arial.ttf'

        with open(FONT_PATH, 'rb') as f:
            font_bytes = BytesIO(f.read())
        return font_bytes


class Category(models.Model):
    title = models.TextField(max_length=250)
    tags = TaggableManager()


    def get_my_tag(self):
        return u", ".join(t.name for t in self.tags.all())

    def get_images(self):

        tags_list = self.tags.values_list('name', flat=True)[::1]
        tags = []

        for tag in tags_list:
            tags.append(tag.strip())

        images=Image.published.filter(tags__name__in =tags).distinct()

        return images.annotate(same_tags=Count('tags')).order_by('-same_tags','-publish')[:3]
        #return images.annotate(same_tags=Count('tags')).order_by('-same_tags', '-downloadCount')[:3]

    def get_all_images(self):

        tags_list = self.tags.values_list('name', flat=True)[::1]
        tags = []

        for tag in tags_list:
            tags.append(tag.strip())

        images=Image.published.filter(tags__name__in =tags).distinct()
        return images.annotate(same_tags=Count('tags')).order_by('-same_tags', '-publish','-downloadCount')

    def total_images(self):
        tags_list = self.tags.values_list('name', flat=True)[::1]
        tags = []
        tags_list = self.tags.values_list('name', flat=True)[::1]
        tags = []

        for tag in tags_list:
            tags.append(tag.strip())

        return len(Image.published.filter(tags__name__in =tags).distinct())


class Collection(models.Model):
    title = models.TextField(max_length=250)
    tags = TaggableManager()
    created = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering =('-created',)

    def get_my_tag(self):
        return u", ".join(t.name for t in self.tags.all())

    def get_image(self):

        tags_list = self.tags.values_list('name', flat=True)[::1]
        tags = []

        for tag in tags_list:
            tags.append(tag.strip())

        images=Image.published.filter(tags__name__in =tags).distinct()

        return images.annotate(same_tags=Count('tags')).order_by('-same_tags','-publish').first()

    def get_all_images(self):

        tags_list = self.tags.values_list('name', flat=True)[::1]
        tags = []

        for tag in tags_list:
            tags.append(tag.strip())

        images=Image.published.filter(tags__name__in =tags).distinct()
        return images.annotate(same_tags=Count('tags')).order_by('-same_tags', '-publish','-downloadCount')

    def total_images(self):
        tags_list = self.tags.values_list('name', flat=True)[::1]
        tags = []
        tags_list = self.tags.values_list('name', flat=True)[::1]
        tags = []

        for tag in tags_list:
            tags.append(tag.strip())

        return len(Image.published.filter(tags__name__in =tags).distinct())


class Notification(models.Model):
    TYPE = (
        ('confirmed', 'confirmed'),
        ('deleted', 'deleted'),
        ('other', 'other'),
    )

    user = models.ForeignKey(User,on_delete=models.CASCADE)
    image = models.ForeignKey(Image, on_delete=models.CASCADE)
    created = models.DateTimeField(auto_now_add=True)
    status = models.BooleanField(default=False) #false =not seen
    type = models.TextField(choices=TYPE, default='other')

    def color(self):
        if self.type == "confirmed":
            return True
        elif self.type == "deleted":
            return False
        else:
            pass

    def message(self):
        if self.type == "confirmed":
            return "Your photo is uploaded"
        elif self.type == "deleted":
            return "Your photo is deleted"
        elif self.type == "other":
            return "other"

    """
    class ImageFilter(django_filters.FilterSet):
        class Meta:
            model = Image
            fields = ['name', 'created', 'downloadCount']
    
    """