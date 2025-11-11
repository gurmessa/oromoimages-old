from django import forms
from django.forms import ModelForm

from imagestock.models import User, Image,  Photographer

user_attrs = {'type': 'text',
              'id': 'inputUsername',
              'class': 'form-control',
              'placeholder': 'Username',
              }

password_attrs = {'type':'password','id': 'inputPassword', 'class': 'form-control', 'placeholder': 'Password'}


class LoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(
        attrs=user_attrs
    ), label="")
    password = forms.CharField(widget=forms.PasswordInput(
        attrs=password_attrs
    ), label="", )


class ProfileForm(ModelForm):
    username = forms.CharField()

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'username', ]
        # 'password','confirm_password'


class UserForm(ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)
    ''' compare password ,check username is unique '''

    username = forms.CharField()

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'username', 'password', 'confirm_password']

    def clean_confirm_password(self):
        cd = self.cleaned_data
        if cd['password'] != cd['confirm_password']:
            raise forms.ValidationError("Password don\'t match")
        else:
            return cd['confirm_password']


class ProfilePicForm(forms.ModelForm):
    telegram_username = forms.CharField(widget=forms.TextInput(
            attrs={'placeholder': '@username'}),
                  label='Telegram username to connect your account with  <a href="https://t.me/oromoimagesadminbot">our bot  </a>'
                                        , required=False)

    class Meta:
        model = Photographer
        fields=('telegram_username','profile_photo')

class ChangePasswordForm(forms.Form):
    old_password = forms.CharField(widget=forms.PasswordInput)
    new_password = forms.CharField(widget=forms.PasswordInput)
    confirm_new_password = forms.CharField(widget=forms.PasswordInput)

    def clean_confirm_new_password(self):
        cd = self.cleaned_data
        if cd['new_password'] != cd['confirm_new_password']:
            raise forms.ValidationError("Passwords are not similar")
        else:
            return cd['confirm_new_password']


class ImageForm(forms.ModelForm):
    nameAfaanOromoo = forms.CharField(widget=forms.TextInput(), label="Title in English", required=False)
    name = forms.CharField(widget=forms.TextInput(), label="Title in afaan oromoo", required=False)

    def clean_nameAfaanOromoo(self):
        cd = self.cleaned_data
        if cd['name'] == "" and cd['nameAfaanOromoo'] == "":
            raise forms.ValidationError("You must fill one of the two")
        else:
            return cd['nameAfaanOromoo']

    class Meta:
        model = Image
        fields = ('image','name', 'nameAfaanOromoo')

        #'imageurl'
'''
class ImageForm(ModelForm):
    name = forms.CharField(widget=forms.TextInput())
    nameAfaanOromoo = forms.CharField(widget=forms.TextInput(),label="Name in afaan oromoo",required=False)

    #,'tags'
    class Meta:
        model = Image
        fields = [ 'name', 'nameAfaanOromoo', 'category']
        #'imageurl',
'''


class ImageEditForm(ModelForm):
    name = forms.CharField(widget=forms.TextInput())
    #,'tags'
    class Meta:
        model = Image
        fields = ['name']

