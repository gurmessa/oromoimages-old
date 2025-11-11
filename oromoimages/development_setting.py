from .base_setting import *


# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True


ALLOWED_HOSTS = ['192.168.57.1','127.0.0.1','192.168.43.97','localhost','localtest.me','project.localtest.me']



'''
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'OPTIONS': {
            'read_default_file': '/etc/mysql/my.cnf',
        },
    }
}
'''
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.path.join(BASE_DIR,'db.sqlite3'),
    }
}

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'  # During development only

TOKEN = '123'

MEDIA_ROOT= os.path.join(BASE_DIR,'media')
MEDIA_URL='/media/'

