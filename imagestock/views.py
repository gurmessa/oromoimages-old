import json
import random
from django.contrib.auth.decorators import login_required
from django.core import serializers
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, get_object_or_404, render_to_response

# Create your views here.
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import FormView
from taggit.models import Tag
from imagestock.models import Image, Category, Photographer, User,Collection
from watson import search as watson
from django.db.models import Count

def home_page(request):
    """TODO
        jumbtron image selection
    """

    list_categories = []

#    categories = Category.objects.all()
    categories2 = Category.objects.all()
    collections = Collection.objects.all()


    tags = Image.tags.most_common()[:21]

    """
        pagination
    """
    #background = random.randint(1, 5)

    return render(request,'imagestock/home.html',{
        'tags':tags,
        'categories':categories2,
     #   'background':background,
        'collections':collections
    },)


def image_category(request, category=None, tag=None, username=None, type=None ,collection=None):
    if category:
        category= get_object_or_404(Category, title=category)
        object_list = category.get_all_images()
        category = category.title
    elif collection:
        collection= get_object_or_404(Collection, title=collection)
        object_list = collection.get_all_images()
        category = collection.title
            
    elif tag:
        object_list = Image.published.filter(tags__name__iexact=tag).order_by('-publish')
        category = tag

    elif username:
        #user = User.objects.filter(username=username).first()
        user = get_object_or_404(User, username =username)
        photographer = Photographer.objects.get(user=user)
        object_list = Image.published.filter(uploadedBy=photographer)
    #new images
    elif type:
        if type == 'new':
            object_list = Image.published.all().order_by('-publish')
            category = 'New'
        elif type== 'popular':
            object_list = Image.published.all().order_by('-viewCount')
            #object_list = Image.published.annotate(like_count=Count('users_like')).order_by('-publish').order_by('-like_count')
            category = 'Popular'
        elif type== 'trending':
            object_list = Image.published.all().order_by('-downloadCount')
            category='Trending'

    paginator = Paginator(object_list,15)
    page=request.GET.get('page')

    try:
        images=paginator.page(page)
    except PageNotAnInteger:
        images=paginator.page(1)
    except EmptyPage:
        images=paginator.page(paginator.num_pages)

    #d=serializers.serialize('json',[images,])
    #return HttpResponse(d)

    data={'page': page, 'images': images, 'category': category}
    if username:
        data['user']=user
        data['photographer']=Photographer.objects.get(user=user)



    return render(request,'imagestock/category_2.html',data)

'''
def popular_images(request,pk):
    pass
def trending_images(request,pk):
    pass
def random_images(request,pk):
    pass
'''
def view_image_page(request,slug):
    image=get_object_or_404(Image,slug=slug)
    image.viewed()

    if image.modified_image:
        pass
    else:
        image.duplicate()
        image.draw_watermark()


    #similar images
    image_tags=image.tags.values_list('id', flat=True)
    similar_images=Image.published.filter(tags__in=image_tags).exclude(id=image.id)
    similar_images=similar_images.annotate(same_tags=Count('tags')).order_by('-same_tags','-publish')[:12]

    return render(request,'imagestock/view_image.html',{'image':image,'similar_images':similar_images})


def download_image(request,slug):
    image = get_object_or_404(Image, slug=slug)
    image.downloadCount = image.downloadCount+1
    image.save()

    if image.modified_image:
        pass
    else:
        image.duplicate()
        image.draw_watermark()

    # similar images
    image_tags = image.tags.values_list('id', flat=True)
    similar_images = Image.published.filter(tags__in=image_tags).exclude(id=image.id)
    similar_images = similar_images.annotate(same_tags=Count('tags')).order_by('-same_tags', '-publish')[:12]

    return render(request, 'imagestock/download.html', {'image': image,'similar_images':similar_images})


def search_page(request):

    query = request.GET.get("query")

    images_list = watson.filter(Image, query)


    # if len(images_list) == 0:
      #  images_list= Image.published.filter(tags__name__iexact=query)

    #fuzzy search implementation

    paginator = Paginator(images_list, 15)
    page = request.GET.get('page')

    try:
        images = paginator.page(page)
    except PageNotAnInteger:
        images = paginator.page(1)
    except EmptyPage:
        images = paginator.page(paginator.num_pages)

    search_results="Search results :"
    if query is not None:
        search_results+=query

    return render(request, 'imagestock/category_2.html',
                  {'page': page, 'images': images, 'category': search_results,'query':query},)

def autocomplete(request):
    data = request.GET
    name = data.get("term")
    if name:
        images = Image.published.filter(name__icontains= name)
        images2 = Image.published.filter(nameAfaanOromoo__icontains= name)
    else:
        images = Image.published.all()
        images2 = Image.published.all()
    results = []
    for image in images:
        image_json = {}
        image_json['id'] = image.pk
        image_json['label'] = image.name
        image_json['value'] = image.name
        results.append(image_json)

    for image in images2:
        image_json = {}
        image_json['id'] = image.pk
        image_json['label'] = image.nameAfaanOromoo
        image_json['value'] = image.nameAfaanOromoo
        results.append(image_json)



    data = json.dumps(results)
    mimetype = 'application/json'
    return HttpResponse(data, mimetype)


@csrf_exempt
@login_required
def image_like(request):
    slug = request.GET.get('slug')
    action = request.GET.get('action')
    try:
        image = Image.published.get(slug=slug)
        if action == 'like':
            image.users_like.add(request.user)
        else:
            image.users_like.remove(request.user)
        return JsonResponse({'status':'ok'})

    except:
        pass

def handler404(request, exception, template_name="404.html"):
    response = render_to_response("imagestock/404.html")
    response.status_code = 404
    return response

def handler500(request, exception, template_name="404.html"):
    response = render_to_response("imagestock/404.html")
    response.status_code = 500
    return response


def ads_text(request):
    txt ="google.com, pub-5504593159538275, DIRECT, f08c47fec0942fa0"
    
    '''
    #"Infolinks.com, 3167985 , DIRECT \n" \
    "rubiconproject.com, 20322, RESELLER, 0bfd66d529a55807\n" \
    "google.com, pub-6373315980741255, RESELLER, f08c47fec0942fa0\n" \
    "google.com, pub-4299156005397946, RESELLER, f08c47fec0942fa0\n" \
    "Adtech.com, 11409, RESELLER\n" \
    "appnexus.com, 3251, RESELLER\n" \
    "Pubmatic.com, 60809,RESELLER,5d62403b186f2ace\n" \
    "appnexus.com, 1908, RESELLER, f5ab79cb980f11d1\n" \
    "google.com, pub-9685734445476814, RESELLER, f08c47fec0942fa0#\n" \
    "aol.com, 6202, RESELLER\n" \
    "aol.com, 17744, RESELLER\n" \
    "lkqd.net, 295, RESELLER, 59c49fa9598a0117\n" \
    "lkqd.com, 295, RESELLER, 59c49fa9598a0117\n" \
    "Freewheel.tv, 482337, RESELLER\n" \
    "Freewheel.tv, 480609, RESELLER\n" \
    "revcontent.com, 29124, RESELLER\n" \
    "appnexus.com, 7666, RESELLER, f5ab79cb980f11d1\n" \
    "advertising.com, 8603, RESELLER\n" \
    "advertising.com, 3531, RESELLER\n" \
    "appnexus.com, 3364, RESELLER\n" \
    "Indexexchange.com, 183756, RESELLER\n" \
    "openx.com, 539154393, RESELLER\n" \
    "rubiconproject.com, 156042, RESELLER, 0bfd66d529a55807\n" \
    "rubiconproject.com, 16698, RESELLER, 0bfd66d529a55807\n" \
    "deepintent.com, 100004190, RESELLER, 4a5487c769369a8c \n" \
    "pubmatic.com, 156872, RESELLER, 5d62403b186f2ace\n" \
    "taboola.com,1139936,RESELLER,c228e6794e811952\n" \
    "taboola.com,1135488,RESELLER,c228e6794e811952\n" \
    "contextweb.com, 559988, RESELLER, 89ff185a4c4e857c\n" \
    "rhythmone.com, 2221906906,DIRECT,a670c89d4a324e47\n" \
    "districtm.io, 101519, RESELLER\n" \
    "coxmt.com, 2000067907202, RESELLER\n" \
    "openx.com, 537143344, RESELLER\n" \
    "indexexchange.com, 175407, RESELLER\n" \
    "pubmatic.com,156078, RESELLER, 5d62403b186f2ace\n" \
    "33across.com, 0010b00002CpYhEAAV, RESELLER, bbea06d9c4d2853c\n" \
    "rubiconproject.com, 16414, RESELLER, 0bfd66d529a55807\n" \
    "pubmatic.com, 156423, RESELLER, 5d62403b186f2ace\n" \
    "rhythmone.com, 2439829435, RESELLER, a670c89d4a324e47 \n" \
    "indexexchange.com, 185506, RESELLER  \n" \
    "appnexus.com, 1356, RESELLER, f5ab79cb980f11d1 \n" \
    "emxdgt.com, 326,RESELLER, 1e1d41537f7cad7f \n" \
    "sonobi.com, f0e1159c80, RESELLER \n" \
    "Smartadserver.com,3238,RESELLER \n" \
    "contextweb.com,560288,RESELLER,89ff185a4c4e857c \n" \
    "pubmatic.com,156439,RESELLER \n" \
    "pubmatic.com, 154037,RESELLER \n" \
    "rubiconproject.com,16114,RESELLER, 0bfd66d529a55807 \n" \
    "openx.com,537149888,RESELLER,6a698e2ec38604c6 \n" \
    "sovrn.com, 257611,RESELLER, fafdf38b16bf6b2b \n" \
    "appnexus.com,3703,RESELLER,f5ab79cb980f11d1 \n" \
    "EMXDGT.com, 68, RESELLER, 1e1d41537f7cad7f \n" \
    #"google.com, pub-5995202563537249, RESELLER, f08c47fec0942fa0 \n" \
    "rubiconproject.com, 17262, RESELLER, 0bfd66d529a55807\n" \
    "indexexchange.com, 184311, RESELLER \n"
    '''
    
    filename = "ads.txt"

    response = HttpResponse(txt, content_type='text/plain')
    response['Content-Disposition'] = 'attachment; filename={0}'.format(filename)

    return response

def ssl_file(request):
    txt ="DED66803D6C2DC4F16EFAC51FD3B1F8F2C2C1BB5A51F315B1B8CB8B0AAC61AFA comodoca.com 5e044aea366bd"
    
    filename = "5535647B09160FF98667179A87F20F56.txt"

    response = HttpResponse(txt, content_type='text/plain')
    response['Content-Disposition'] = 'attachment; filename={0}'.format(filename)

    return response