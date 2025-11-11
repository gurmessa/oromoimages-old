from datetime import datetime,timedelta

from django.contrib import messages
from django.contrib.auth import logout, authenticate, login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.http import HttpResponseRedirect, HttpResponse, request, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.decorators import method_decorator
from django.views import generic, View
from django.views.decorators.csrf import csrf_exempt
from rest_framework import generics

from account.decorator import photographer_required
from account.forms import UserForm, LoginForm, ImageForm, ChangePasswordForm, ProfileForm, ImageEditForm, ProfilePicForm
from account.serializer import ImageSerializer
from imagestock.models import Photographer, User, Category, Image, Notification,Collection

'''
def signin_photographer(request):
    if request.method == 'POST':
        form=LoginForm(request.POST)

        if form.is_valid():
            cd=form.cleaned_data

            user=authenticate(username=cd['username'],password=cd['password'])

            if user is not None:
                if user.is_active and user.is_photographer:
                    login(request,user)
                    return redirect('account:dashboard')
                    #return HttpResponse('logged in succesfully')

                elif user.is_photographer == False:
                    form.add_error("", ValidationError("You are not registered as a photographer"))

                else:
                    form.add_error("", ValidationError("Disabled account"))

                return render(request, 'account/signin.html', {'form': form, })
            else:
                form.add_error("",ValidationError("Password don\'t match"))

                return render(request, 'account/signin.html', {'form':form,})

    else:
        form = LoginForm()

    return render(request, 'account/signin.html', {'form':form})

'''

def signout_photographer(request):
    logout(request)
    return redirect('account:signin')
    #return render(request, 'account/signout.html', )


def signup_photographer(request):
    if request.method =='POST':

        user_form = UserForm(request.POST)

        if user_form.is_valid():
            new_user = user_form.save(commit=False)
            # new_user.is_photographer=True
            new_user.set_password(user_form.cleaned_data['password'])
            new_user.save()
            
            Photographer(user=new_user).save()

            form = LoginForm()
            signed_up=True

            return render(request,'registration/login.html',
                          {'form': form,'signed_up':signed_up}
            )
            #return redirect('account:signin',{'signed_up':signed_up})

    else:
        user_form = UserForm()

    return render(request, 'account/signup.html', {'form': user_form, })

@login_required
@photographer_required
def edit_profile(request):

    if request.method == 'POST':
        user_form =ProfileForm(instance=request.user,data=request.POST)
        profile_form=ProfilePicForm(instance=Photographer.objects.get(user=request.user),
                                     data=request.POST,files=request.FILES)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request,'Profile updated succesfully')
        else:
            messages.error(request, 'Error updating your profile')
    else:
        user_form=ProfileForm(instance=request.user)
        profile_form=ProfilePicForm(instance=Photographer.objects.get(user=request.user))

    return render(request,'account/editprofile.html'
                  ,{'user_form':user_form,'profile_form':profile_form})


'''thod_decorator(photographer_required, name='dispatch')
class EditProfile(generic.UpdateView):
    model = User
    context_object_name = 'user'
    form_class = ProfileForm
    template_name = 'account/editprofile.html'

    def get_object(self, queryset=None):
        return self.request.user

    def post(self, request, *args, **kwargs):
        current_user = self.get_object()
        form = self.form_class(request.POST,instance=current_user)
        if form.is_valid():
            updated_user=form.save(commit=False,)
            #updated_user.set_password(form.cleaned_data['password'])
            updated_user.save()

            #login(request, updated_user)

            return redirect("account:profile")
        else:
            return HttpResponse("unsuccesful" +form.errors)
'''


@method_decorator(login_required, name='dispatch')
class ShowProfile(generic.DetailView):
    model = User
    context_object_name = 'user'
    template_name = 'account/profile.html'

    def get_object(self, queryset=None):
        return self.request.user


@login_required
@photographer_required
def dashboard_photographer(request):
    p = Photographer.objects.get(user=request.user)

    images = Image.published.all().filter(uploadedBy=p).order_by('-publish')[:3]

    return render(request, 'account/dashboard/index.html',{
        'photographer':p,
        'images':images
    })


@login_required
@photographer_required
def stats(request):
    p = Photographer.objects.get(user=request.user)
    images = Image.published.filter(uploadedBy=p)

    return render(request, 'account/dashboard/tables.html', {
        'images': images
    })


@login_required
@photographer_required
def charts(request):
    return render(request, 'account/dashboard/charts.html', )



'''
@login_required
@photographer_required
def upload_photo(request):
    if request.method == 'GET':
        form=ImageForm()
        return render(request, 'account/upload_photo.html',{'form':form} )

    elif request.method == 'POST':
        form = ImageForm(request.POST,request.FILES)

        if form.is_valid():
            image = form.save(commit=False)
            p=Photographer.objects.get(user=request.user)
            image.uploadedBy=p
            image.save()

            hidden_tags=request.POST['hidden-tags']
            new_tags=hidden_tags.split(',')
            for new_tag in new_tags:
                image.tags.add(new_tag)

            image.save()

            return redirect('account:photos')
        else:
            form = ImageForm()
            form.add_error("",ValidationError("Invalid"))

            return render(request, 'account/upload_photo.html', {'form': form, })
'''

@csrf_exempt
@login_required
@photographer_required
def upload_image(request):
    if request.method == 'GET':
        return render(request, 'account/upload_photo2.html',)

    elif request.method == 'POST':
        form = ImageForm(request.POST, request.FILES)
        if form.is_valid():
            image = form.save(commit=False)
            #image.category_id=1
            image.image = request.FILES['image'] # None #temporaty offline mode
            image.imageurl = request.FILES['image']
            p = Photographer.objects.get(user=request.user)
            image.uploadedBy = p

            if p.is_approved:
                image.status = 'published'
            image.save()



            hidden_tags = request.POST['hidden-tags']
            new_tags = hidden_tags.split(',')
            for new_tag in new_tags:
                image.tags.add(new_tag.strip())

            image.save()
            image.update_tags()

            data = {'is_valid': True, 'name': image.imageurl.name, 'url': image.imageurl.url}
        else:

            data = {'is_valid': False,'form_error':form.errors}
        return JsonResponse(data)


@login_required
@photographer_required
def edit_published_photo(request,pk):
    p = Photographer.objects.get(user=request.user)
    image = get_object_or_404(Image,uploadedBy=p, pk=pk)
    image.tags.clear()
    hidden_tags = request.POST['hidden-tags']
    new_tags = hidden_tags.split(',')
    for new_tag in new_tags:
        image.tags.add(new_tag.strip())

    image.name = request.POST['name']
    image.nameAfaanOromoo = request.POST['nameAfaanOromoo']
    image.save()
    image.update_tags()
    #return HttpResponse(new_tags[0])
    #return redirect('account:photos')

    data = {
        'name':image.name,
        'nameAfaanOromoo':image.nameAfaanOromoo,
        'tags':image.get_my_tag(),
        'status': 'ok'
    }
    return JsonResponse(data)

@login_required
@photographer_required
def delete_published_photo(request):
    if request.method == "GET":
        id = request.GET.get('id')
        p = Photographer.objects.get(user=request.user)
        image = get_object_or_404(Image,uploadedBy=p, pk=id)
        image.delete_image()

        return JsonResponse({'status': 'ok'})



@login_required
@photographer_required
def delete_unpublished_photo(request,pk):
    p = Photographer.objects.get(user=request.user)
    try:
        image = Image.unpublished.get(uploadedBy=p, pk=pk)
        image.delete()
    except:
        pass
    return redirect('account:drafts')

@login_required
@photographer_required
def confirm_photo(request,pk):
    if request.method=="GET"and request.user.is_superuser:
        try:
            image = Image.unpublished.get(pk=pk)
            image.publish_image()

            notification=Notification()
            notification.image=image
            notification.type="confirmed"
            notification.user=image.uploadedBy.user
            notification.save()

        except:
            pass
        return redirect('account:confirm-photos')


@login_required
@photographer_required
def confirm_photos(request):
    if request.method == "GET" and request.user.is_superuser:
        images = Image.unpublished.all().order_by('-updated')
        return render(request, 'account/confirm-photos.html', {'images': images})


@login_required
@photographer_required
def undelete_deleted_photo(request):
    id = request.GET.get('id')
    if request.method == "GET" and request.user.is_superuser:
        try:
            image = Image.deleted.get( pk=id)
            image.publish_image()

            return JsonResponse({'status': 'ok'})

        except:
            return JsonResponse({'status': 'error'})


@login_required
@photographer_required
def delete_deleted_photo(request):
    id = request.GET.get('id')
    if request.method == "GET" and request.user.is_superuser:
        try:
            image = Image.deleted.get(pk=id)
            image.delete()
            return JsonResponse({'status': 'ok'})
        except:
            return JsonResponse({'status': 'error'})


@login_required
@photographer_required
def deleted_photos(request):
    if request.method == "GET" and request.user.is_superuser:
        images = Image.deleted.all().order_by('-updated')
        return render(request, 'account/deleted-photos.html', {'images': images})


@login_required
@photographer_required
def edit_unpublished_photo(request,pk):
    p = Photographer.objects.get(user=request.user)
    try:
        image = Image.unpublished.get(uploadedBy=p, pk=pk)
        image.tags.clear()
        hidden_tags = request.POST['hidden-tags']
        new_tags = hidden_tags.split(',')
        for new_tag in new_tags:
            image.tags.add(new_tag.strip())

        image.name=request.POST['name']
        image.nameAfaanOromoo=request.POST['nameAfaanOromoo']
        image.save()
        image.update_tags()
        return redirect('account:drafts')
    except:
        pass

@login_required
@photographer_required
def photos_by_photographer(request):
    if request.method=="GET":
        p = Photographer.objects.get(user=request.user)
        object_list = Image.published.all().filter(uploadedBy=p)

        paginator = Paginator(object_list, 9)
        page = request.GET.get('page')

        try:
            images = paginator.page(page)
        except PageNotAnInteger:
            images = paginator.page(1)
        except EmptyPage:
            images = paginator.page(paginator.num_pages)


        form =ImageEditForm()
        return render(request, 'account/photos.html', {'images':images,'form':form,'page': page})

@login_required
@photographer_required
def drafts_by_photographer(request):
    p = Photographer.objects.get(user=request.user)
    images = Image.unpublished.all().filter(uploadedBy=p)
    form = ImageEditForm()
    return render(request, 'account/drafts.html', {'images': images, 'form': form})


@login_required
@photographer_required
def change_password(request):
    if request.method == 'POST':
        form = ChangePasswordForm(request.POST)

        if form.is_valid():
            cd = form.cleaned_data
            user = request.user

            if user.check_password(cd['old_password']):
                user.set_password(cd['confirm_new_password'])
                user.save()
            else:
                form.add_error("old_password","Wrong credentials")
                return render(request, 'account/dashboard/change-password.html', {'form': form})
            #if cd['new_password']==cd['confirm_new_password']:
    elif request.method == 'GET':
        form = ChangePasswordForm()

    return render(request, 'account/dashboard/change-password.html', {'form':form})

@csrf_exempt
@login_required
@photographer_required
def get_upload_stats(request):
    if request.method == "GET":
        p = Photographer.objects.get(user=request.user)

        data={}
        view_counts=[]
        dates=[]


        for i in range(15):
            date1= datetime.today() - timedelta(days=i)
            date2= date1 - timedelta(days=1)
            dd=date1.strftime("%B %d")

            c = Image.all.filter(uploadedBy=p, publish__gt=date2, publish__lte=date1).count()

            view_counts.insert(0,c)
            dates.insert(0,dd)

        #   v,d=__get_view_info(i)
          #  view_counts.insert(0,v)
           # dates.insert(0,d)
        data['dates']=dates
        data['view_counts']=view_counts

        return JsonResponse(data)



@csrf_exempt
@login_required
@photographer_required
def get_download_stats(request):
    p = Photographer.objects.get(user=request.user)
    if request.method=="GET":
        months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

        current_month=datetime.now().month
        current_year = datetime.now().year

        data = {}
        download_counts = []
        labels = []

        for i in range(7):
            if i != 0:
                current_month = current_month-1
                if current_month < 1:
                    current_month = 12
                    current_year = current_year-1

            downloads = sum(Image.published.filter(uploadedBy=p,publish__month=current_month,publish__year=current_year).values_list('downloadCount',flat=True))
            label = months[current_month-1]+" " + current_year.__str__()
            download_counts.insert(0,downloads)
            labels.insert(0,label)

        data['labels'] = labels
        data['download_counts'] = download_counts

        return JsonResponse(data)


@csrf_exempt
@login_required
@photographer_required
def get_pie_chart_stats(request):
    p = Photographer.objects.get(user=request.user)

    data={}
    data['draft'] = Image.unpublished.filter(uploadedBy_id=p).count()
    data['deleted'] = Image.deleted.filter(uploadedBy_id=p).count()
    data['confirmed'] = Image.published.filter(uploadedBy_id=p).count()
    return JsonResponse(data)


@csrf_exempt
@login_required
@photographer_required
def get_notifications(request):
    if request.method == "GET":
        data={}
        image_urls=[]
        messages=[]
        status=[]

        notifications = Notification.objects.filter(user=request.user,status=False)
        for notification in notifications:
            image_urls.append('http://127.0.0.1:8000/media/'+notification.image.imageurl.__str__())
            messages.append(notification.message())
            status.append(notification.color())
            notification.status=True
            notification.save()
        data['img_urls'] = image_urls
        data['messages'] = messages
        data['status'] =status
        return JsonResponse(data)

'''
        image_urls.append('http://127.0.0.1:8000/media/media/36310031_1821139061287479_3878514648365924352_n.jpg')
        messages.append("message2")
        status.append(False)
'''

class AddImage(generics.CreateAPIView):
    serializer_class = ImageSerializer
    model = Image

'''
def ssl(request):
    return HttpResponse("99B5C1879D831BCA5138E93991671184A588014F17B41BFA64A6DD4B097F5DF4 comodoca.com 5c1f659455344", content_type='text/plain; charset=utf8')
'''



@login_required
@photographer_required
def categories(request):
    if request.user.is_superuser:
        if request.method == "GET" :
            categories = Category.objects.all()
            return render(request, 'account/categories.html', {'categories': categories})
        elif request.method == "POST" :
                     
            category = Category()
            category.title = request.POST['title']
            category.save()

            tags_list = request.POST['tags']
            new_tags = tags_list.split(',')

            for new_tag in new_tags:
                category.tags.add(new_tag.strip())
            category.save();    

            return redirect('account:categories')
            

@login_required
@photographer_required
def edit_categories(request,pk):
    if request.method == "POST" and request.user.is_superuser:
        category = Category.objects.get(pk =pk )


        category.tags.clear()
        hidden_tags = request.POST['hidden-tags']
        new_tags = hidden_tags.split(',')
        for new_tag in new_tags:
            category.tags.add(new_tag.strip())

        category.title = request.POST['title']
        category.save()
        #category.update_tags()



        return redirect('account:categories')

@login_required
@photographer_required
def delete_category(request,pk):
    if request.method == "GET" and request.user.is_superuser:
        category = Category.objects.get(pk =pk )
        category.delete()
        return redirect('account:categories')





@login_required
@photographer_required
def collections(request):
    if request.user.is_superuser:
        if request.method == "GET" :
            collections = Collection.objects.all()
            return render(request, 'account/collections.html', {'collections': collections})
        elif request.method == "POST" :
            
            collection = Collection()
            collection.title = request.POST['title']
            collection.save()

            tags_list = request.POST['tags']
            new_tags = tags_list.split(',')
            
            for new_tag in new_tags:
                collection.tags.add(new_tag.strip())
            collection.save();    

            return redirect('account:collections')
            

@login_required
@photographer_required
def edit_collection(request,pk):
    if request.method == "POST" and request.user.is_superuser:
        collection = Collection.objects.get(pk =pk )


        collection.tags.clear()
        hidden_tags = request.POST['hidden-tags']
        new_tags = hidden_tags.split(',')
        for new_tag in new_tags:
            collection.tags.add(new_tag.strip())

        collection.title = request.POST['title']
        collection.save()
        #category.update_tags()



        return redirect('account:collections')





@login_required
@photographer_required
def delete_collection(request,pk):
    if request.method == "GET" and request.user.is_superuser:
        collection = Collection.objects.get(pk =pk )
        collection.delete()
        return redirect('account:collections')


