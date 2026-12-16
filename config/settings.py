"""
Django settings for config project.
"""

import os
from decouple import config


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# =========================================================
# Authentication
# =========================================================

LOGIN_REDIRECT_URL = "blog:home"
LOGIN_URL = "login"
#LOGOUT_REDIRECT_URL = "login"
LOGOUT_REDIRECT_URL = "blog:home"


# =========================================================
# Security
# =========================================================

SECRET_KEY = config('SECRET_KEY')
DEBUG = True
ALLOWED_HOSTS = []


# =========================================================
# Application definition
# =========================================================

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',

    'django.contrib.humanize',

    'blog.apps.BlogConfig',
    'account.apps.AccountConfig',
    'widget_tweaks',
    'crispy_forms',
    'django_gravatar',
    'comment',
    'star_ratings',
    'extensions',
    'crispy_bootstrap4',

    #'allauth',
    #'allauth_apps.apps.AllauthAccountConfig',
    #'allauth.socialaccount',
    #'extensions',
    #'allauth.socialaccount.providers.google',
    #'allauth.socialaccount.providers.microsoft',
    #'allauth.socialaccount.providers.apple',
]


# =========================================================
# Middleware
# =========================================================

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'account.middleware.DeviceSessionMiddleware',

    # Django Allauth
    #'allauth.account.middleware.AccountMiddleware',

    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'blog.middleware.SaveIPAddressMiddleware',
]


ROOT_URLCONF = 'config.urls'


# =========================================================
# Templates
# =========================================================

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [
            os.path.join(BASE_DIR, 'templates')
        ],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.i18n',
            ],
        },
    },
]


WSGI_APPLICATION = 'config.wsgi.application'


# =========================================================
# Database
# =========================================================

#DATABASES = {
#    'default': {
#        'ENGINE': 'django.db.backends.sqlite3',
#        'NAME': os.path.join(BASE_DIR, 'db.sqlite3'),
#    }
#}

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('DB_NAME'),
        'USER': config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': config('DB_HOST', default='127.0.0.1'),
        'PORT': config('DB_PORT', default='5432'),
    }
}


# =========================================================
# Authentication backends
# =========================================================

AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',
    #'allauth.account.auth_backends.AuthenticationBackend',
]


# =========================================================
# Password validation
# =========================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'UserAttributeSimilarityValidator'
        ),
    },
    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'MinimumLengthValidator'
        ),
    },
    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'CommonPasswordValidator'
        ),
    },
    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'NumericPasswordValidator'
        ),
    },
]


# =========================================================
# Internationalization
# =========================================================

LANGUAGE_CODE = 'en'

LANGUAGES = [
    ('en', 'English'),
    ('fa', 'فارسی'),
]

LOCALE_PATHS = [
    os.path.join(BASE_DIR, 'locale'),
]

TIME_ZONE = 'Asia/Tehran'

USE_I18N = True
#USE_L10N = True
#USE_L10N = True
USE_TZ = True


# =========================================================
# Static files
# =========================================================

STATIC_URL = '/static/'

STATICFILES_DIRS = [
    os.path.join(BASE_DIR, "static"),
]


# =========================================================
# Media files
# =========================================================

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')


# =========================================================
# Django Crispy Forms
# =========================================================

CRISPY_TEMPLATE_PACK = 'bootstrap4'


# =========================================================
# Custom user model
# =========================================================

AUTH_USER_MODEL = 'account.User'


# =========================================================
# Django Sites
# =========================================================

SITE_ID = 1


# =========================================================
# Email Configuration
# Gmail SMTP
# =========================================================

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'

EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587

EMAIL_USE_TLS = True
EMAIL_USE_SSL = False

EMAIL_HOST_USER = config('GMAIL_EMAIL')
EMAIL_HOST_PASSWORD = config('GMAIL_APP_PASSWORD')

EMAIL_TIMEOUT = 30


# =========================================================
# Default sender
# =========================================================

DEFAULT_FROM_EMAIL = config('GMAIL_EMAIL')


# =========================================================
# Django Allauth
# =========================================================

SOCIALACCOUNT_LOGIN_ON_GET = False
SOCIALACCOUNT_AUTO_SIGNUP = True
SOCIALACCOUNT_QUERY_EMAIL = True


# =========================================================
# Star Ratings
# =========================================================

STAR_RATINGS_STAR_HEIGHT = 16

# STAR_RATINGS_RANGE = 7
# STAR_RATINGS_ANONYMOUS = True
# STAR_RATINGS_RERATE = False
# STAR_RATINGS_STAR_SPRITE = os.path.join(BASE_DIR, 'img.jpg')

