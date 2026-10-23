from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from django.urls import include, path, re_path

from account.views import Login, Register, activate
from django.conf.urls.i18n import set_language


urlpatterns = [
    # =========================================================
    # MAIN WEBSITE
    # =========================================================
    path('', include('blog.urls')),

    # =========================================================
    # CUSTOM LOGIN
    # =========================================================
    path(
        'login/',
        Login.as_view(),
        name='login'
    ),

    # =========================================================
    # REGISTRATION
    # =========================================================
    path(
        'register/',
        Register.as_view(),
        name='register'
    ),

    # =========================================================
    # ACCOUNT ACTIVATION
    # =========================================================
    re_path(
        r'^activate/(?P<uidb64>[0-9A-Za-z_-]+)/'
        r'(?P<token>[0-9A-Za-z]{1,13}-[0-9A-Za-z]{1,20})/$',
        activate,
        name='activate'
    ),

    # =========================================================
    # PASSWORD RESET
    # =========================================================
    path(
        'password_reset/',
        auth_views.PasswordResetView.as_view(
            template_name='registration/password_reset_form.html',
            email_template_name='registration/password_reset_email.txt',
            html_email_template_name='registration/password_reset_email.html',
            subject_template_name='registration/password_reset_subject.txt',
        ),
        name='password_reset'
    ),

    path(
        'password_reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='registration/password_reset_done.html'
        ),
        name='password_reset_done'
    ),

    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='registration/password_reset_confirm.html'
        ),
        name='password_reset_confirm'
    ),

    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='registration/password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),

    # =========================================================
    # LOGOUT
    # =========================================================
    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    # =========================================================
    # PASSWORD CHANGE
    # =========================================================
    path(
        'password_change/',
        auth_views.PasswordChangeView.as_view(),
        name='password_change'
    ),

    path(
        'password_change/done/',
        auth_views.PasswordChangeDoneView.as_view(),
        name='password_change_done'
    ),

    # =========================================================
    # STAR RATINGS
    # =========================================================
    re_path(
        r'^ratings/',
        include('star_ratings.urls', namespace='ratings')
    ),

    # =========================================================
    # ACCOUNT DASHBOARD
    # =========================================================
    path(
        'account/',
        include('account.urls')
    ),

    # =========================================================
    # ADMIN
    # =========================================================
    path(
        'admin/',
        admin.site.urls
    ),

    # =========================================================
    # COMMENTS
    # =========================================================
    path(
        'comment/',
        include('comment.urls')
    ),

    # =========================================================
    # LANGUAGE SWITCHING
    # =========================================================
    path(
        'i18n/setlang/',
        set_language,
        name='set_language'
    ),
]


# =========================================================
# MEDIA FILES
# =========================================================
urlpatterns += static(
    settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT
)
