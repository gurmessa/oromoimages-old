from .base_setting import *

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False


ALLOWED_HOSTS = ['178.128.206.67','www.oromoimages.com','oromoimages.com']


DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql_psycopg2',
        'NAME': 'oromo_images',
        'USER': 'u_admin',
        'PASSWORD': 'u_p?postgres',
        'HOST': 'localhost',
        'PORT': '',
    }
}

STATIC_ROOT = "/home/u_admin/static/oromoimages/"
'''
EMAIL_HOST = 'smtp.sendgrid.net'
EMAIL_PORT = 587
EMAIL_HOST_USER = 'testsite_app'
EMAIL_HOST_PASSWORD = 'mys3cr3tp4ssw0rd'
EMAIL_USE_TLS = True
DEFAULT_FROM_EMAIL = 'TestSite Team <noreply@example.com>'
'''

TOKEN = '78d8045d684abd2eece923758f3cd781489df3a48e1278982466017f'

MEDIA_ROOT= '/home/u_admin/oromoimages/media'
MEDIA_URL='/media/'

