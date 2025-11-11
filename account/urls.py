from django.urls import path, include
from  .views import *
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy

app_name='account'

urlpatterns = [

    #path('signin',signin_photographer,name='signin'),
    #path('signout', signout_photographer, name='signout'),
    path('signup',signup_photographer,name='signup'),
    #path('forgot-password', forgot_password, name='forgot-password'),

    path('profile', ShowProfile.as_view(), name='profile'),
    path('edit-profile',edit_profile,name='edit-profile'),
    path('change-password',change_password, name='change-password'),
    path('photos',photos_by_photographer,name='photos'),
    path('drafts',drafts_by_photographer,name='drafts'),
    path('upload', upload_image, name='upload'),
    path('edit-published-photo/<int:pk>',edit_published_photo, name='edit-published-photo'),
    path('delete-published-photo',delete_published_photo, name='delete-published-photo'),
    path('edit-unpublished-photo/<int:pk>', edit_unpublished_photo, name='edit-unpublished-photo'),
    path('delete-unpublished-photo/<int:pk>', delete_unpublished_photo, name='delete-unpublished-photo'),
    path('confirm-photo/<int:pk>',confirm_photo,name='confirm-photo'),
    path('confirm-photos',confirm_photos,name='confirm-photos'),
    path('deleted-photos',deleted_photos,name='deleted-photos'),
    path('confirm-photo/<int:pk>', confirm_photo, name='confirm-photo'),
    path('confirm-photo/<int:pk>', confirm_photo, name='confirm-photo'),
    path('delete-deleted-photo', delete_deleted_photo, name='delete-deleted-photo'),
    path('undelete-deleted-photo', undelete_deleted_photo, name='undelete-deleted-photo'),
    path('charts',charts,name='charts'),
    path('stats',stats,name='stats'),
    path('get_upload_stats',get_upload_stats,name='get_upload_stats'),
    path('get_pie_chart_stats', get_pie_chart_stats, name='get_pie_chart_stats'),
    path('get_download_stats', get_download_stats, name='get_download_stats'),
    path('get-notifications',get_notifications,name='get-notifications'),
    path('',dashboard_photographer,name="dashboard"),
#template_name="account/signin.html"
    path('login', auth_views.LoginView.as_view(), name='login'),
    path('logout', auth_views.LogoutView.as_view(), name='logout'),
    path('logout-then-login',auth_views.logout_then_login,name='logout-then-login'),

    path('password-reset',
         auth_views.PasswordResetView.as_view(success_url=reverse_lazy('account:password_reset_done')),
         name='password_reset'),
    path('password-reset/done',auth_views.PasswordResetDoneView.as_view(),name='password_reset_done'),
    path('password-reset/confirm/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(success_url=reverse_lazy('account:password_reset_complete')),
         name='password_reset_confirm'),
    path('password-reset/complete',auth_views.PasswordResetCompleteView.as_view(),
         name='password_reset_complete'),

    path('api/upload_image', AddImage.as_view()),


    path('categories', categories, name='categories'),
    path('categories', categories, name='add-category'),
    path('categories/<int:pk>', edit_categories, name='edit-category'),
    path('category_delete/<int:pk>', delete_category, name='delete-category'),

    path('collections', collections, name='collections'),
    path('collections', collections, name='add-collection'),
    path('collections/<int:pk>', edit_collection, name='edit-collection'),
    path('collection_delete/<int:pk>', delete_collection, name='delete-collection'),




]

