from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib.auth.views import LoginView
from django.views.generic import (
    ListView,
    CreateView,
    UpdateView,
    DeleteView,
    TemplateView,
)

from .models import (
    User,
    ProfilePhoto,
    Favorite,
    Watchlist,
    WatchHistory,
    UserMovieRating,
    AccountPreference,
    LoginHistory,
    DeviceSession,
)

from .forms import (
    ProfileForm,
    ProfilePhotoUploadForm,
    SignupForm,
    EmailLoginForm,
    AccountSettingsForm,
)

from .mixins import (
    FieldsMixin,
    FormValidMixin,
    AuthorAccessMixin,
    AuthorsAccessMixin,
    SuperUserAccessMixin,
)

from blog.models import (
    Article,
    Movie,
    Genre,
    Comment,
)

from django.contrib.sites.shortcuts import get_current_site
from django.utils.encoding import force_bytes, force_str
from django.utils.http import (
    urlsafe_base64_encode,
    urlsafe_base64_decode,
)

from django.template.loader import render_to_string
from django.core.mail import EmailMessage
from .tokens import account_activation_token
from django.contrib import messages
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_GET, require_POST
from django.contrib.sessions.models import Session
import json
from django.http import JsonResponse
from django.db.models import Avg, Q
from django.contrib.contenttypes.models import ContentType
from comment.models import Comment as AppComment
from django.contrib.auth.forms import PasswordChangeForm


# =========================================================
# OLD ARTICLE MANAGEMENT
# =========================================================
def get_user_app_comments(user):
    """
    Return central-app comments belonging to this user.

    Also include anonymous comments submitted with the
    user's email address, when an email address is available.
    """
    queryset = AppComment.objects.filter(user=user)

    if user.email:
        queryset = AppComment.objects.filter(
            Q(user=user)
            | Q(
                user__isnull=True,
                email__iexact=user.email,
            )
        )

    return queryset


class ArticleList(AuthorsAccessMixin, ListView):

    template_name = "registration/home.html"

    def get_queryset(self):
        if self.request.user.is_superuser:
            return Article.objects.all()

        return Article.objects.filter(
            author=self.request.user
        )


class ArticleCreate(
    AuthorsAccessMixin,
    FormValidMixin,
    FieldsMixin,
    CreateView
):

    model = Article
    template_name = "registration/article-create-update.html"


class ArticleUpdate(
    AuthorAccessMixin,
    FormValidMixin,
    FieldsMixin,
    UpdateView
):

    model = Article
    template_name = "registration/article-create-update.html"


class ArticleDelete(
    SuperUserAccessMixin,
    DeleteView
):

    model = Article
    success_url = reverse_lazy("account:dashboard")
    template_name = "registration/article_confirm_delete.html"


# =========================================================
# ACCOUNT DASHBOARD
# =========================================================

class Dashboard(LoginRequiredMixin, TemplateView):

    template_name = "registration/dashboard.html"

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        user = self.request.user

        context["favorite_count"] = Favorite.objects.filter(
            user=user
        ).count()

        context["watchlist_count"] = Watchlist.objects.filter(
            user=user,
            movie__is_published=True,
        ).count()

        context["history_count"] = WatchHistory.objects.filter(
            user=user
        ).count()

        context["rating_count"] = UserMovieRating.objects.filter(
            user=user
        ).count()

        #context["comment_count"] = AppComment.objects.filter(
        #    user=user
        #).count()
        context["comment_count"] = get_user_app_comments(user).count()

        context["continue_watching"] = WatchHistory.objects.filter(
            user=user
        ).select_related("movie").order_by("-watched_at", "-id")[:5]

        context["favorites"] = Favorite.objects.filter(
            user=user
        ).select_related("movie")[:6]

        context["watchlist"] = Watchlist.objects.filter(
            user=user,
            movie__is_published=True,
        ).select_related("movie")[:6]

        context["recent_movies"] = Movie.objects.filter(
            is_published=True
        ).order_by("-created")[:6]

        context["trending_movies"] = Movie.objects.filter(
            is_published=True
        ).order_by(
            "-rating",
            "-rating_count"
        )[:6]

        return context



# =========================================================
# SHARED ACCOUNT SIDEBAR CONTEXT
# =========================================================

class AccountSidebarContextMixin:

    sidebar_active_page = ""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        context["active_page"] = self.sidebar_active_page

        context["favorite_count"] = Favorite.objects.filter(
            user=user,
            movie__is_published=True,
        ).count()

        context["watchlist_count"] = Watchlist.objects.filter(
            user=user,
            movie__is_published=True,
        ).count()

        context["history_count"] = WatchHistory.objects.filter(
            user=user,
            movie__is_published=True,
        ).count()

        #context["comment_count"] = Comment.objects.filter(
        #    user=user,
        #).count()
        context["comment_count"] = get_user_app_comments(user).count()

        context["rating_count"] = UserMovieRating.objects.filter(
            user=user
        ).count()

        #context["active_page"] = "dashboard"
        
        return context


# =========================================================
# MOVIES
# =========================================================

class AccountMovies(LoginRequiredMixin, ListView):

    template_name = "registration/movies.html"
    context_object_name = "movies"
    paginate_by = 12

    def get_queryset(self):

        return Movie.objects.filter(
            is_published=True,
            content_type="movie"
        ).order_by(
            "-release_year",
            "-created"
        )


# =========================================================
# SERIES
# =========================================================

class AccountSeries(LoginRequiredMixin, ListView):

    template_name = "registration/series.html"
    context_object_name = "movies"
    paginate_by = 12

    def get_queryset(self):

        return Movie.objects.filter(
            is_published=True,
            content_type__in=[
                "series",
                "tv_show",
            ]
        ).order_by(
            "-release_year",
            "-created"
        )


# =========================================================
# GENRES
# =========================================================

class AccountGenres(LoginRequiredMixin, ListView):

    template_name = "registration/genres.html"
    context_object_name = "genres"

    def get_queryset(self):

        return Genre.objects.filter(
            status=True
        ).order_by("title_en")


# =========================================================
# SEARCH
# =========================================================

class AccountSearch(LoginRequiredMixin, ListView):

    template_name = "registration/search.html"
    context_object_name = "movies"
    paginate_by = 12

    def get_queryset(self):

        query = self.request.GET.get("q", "").strip()

        if not query:
            return Movie.objects.none()

        return Movie.objects.filter(
            is_published=True
        ).filter(
            title_en__icontains=query
        ).order_by(
            "-release_year",
            "-created"
        )

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        context["search_query"] = self.request.GET.get(
            "q",
            ""
        ).strip()

        return context



# =========================================================
# FAVORITES
# =========================================================

class Favorites(LoginRequiredMixin, AccountSidebarContextMixin, ListView):
    sidebar_active_page = "favorites"
    template_name = "registration/favorites.html"
    context_object_name = "favorites"
    paginate_by = 20

    def get_queryset(self):
        return (
            Favorite.objects
            .filter(
                user=self.request.user,
                movie__is_published=True,
            )
            .select_related("movie")
            .order_by("-id")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        page_obj = context.get("page_obj")

        if page_obj:
            context["page_range"] = (
                page_obj.paginator.get_elided_page_range(
                    page_obj.number,
                    on_each_side=1,
                    on_ends=2,
                )
            )

        return context


# =========================================================
# WATCHLIST
# =========================================================

class WatchlistView(LoginRequiredMixin, AccountSidebarContextMixin, ListView):
    sidebar_active_page = "watchlist"
    template_name = "registration/watchlist.html"
    context_object_name = "watchlist"
    paginate_by = 20

    def get_queryset(self):
        return (
            Watchlist.objects
            .filter(
                user=self.request.user,
                movie__is_published=True,
            )
            .select_related("movie")
            .order_by("-created", "-id")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        page_obj = context.get("page_obj")

        if page_obj:
            context["page_range"] = (
                page_obj.paginator.get_elided_page_range(
                    page_obj.number,
                    on_each_side=1,
                    on_ends=2,
                )
            )

        return context

# =========================================================
# WATCH HISTORY
# =========================================================

class History(LoginRequiredMixin, AccountSidebarContextMixin, ListView):
    sidebar_active_page = "history"
    template_name = "registration/history.html"
    context_object_name = "history"
    paginate_by = 20

    def get_queryset(self):
        return (
            WatchHistory.objects
            .filter(
                user=self.request.user,
                movie__is_published=True,
            )
            .select_related("movie")
            .order_by("-watched_at", "-id")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        page_obj = context["page_obj"]

        context["page_range"] = (
            page_obj.paginator.get_elided_page_range(
                page_obj.number,
                on_each_side=1,
                on_ends=2,
            )
        )

        return context


# =========================================================
# MY COMMENTS
# =========================================================

class MyComments(
    LoginRequiredMixin,
    AccountSidebarContextMixin,
    ListView,
):
    sidebar_active_page = "comments"
    template_name = "registration/my-comments.html"
    context_object_name = "comments"
    paginate_by = 20

    def get_queryset(self):
        movie_content_type = ContentType.objects.get_for_model(Movie)

        return (
            get_user_app_comments(self.request.user)
            .filter(content_type=movie_content_type)
            .select_related("content_type")
            .order_by("-posted", "-id")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        page_obj = context.get("page_obj")
        if page_obj:
            context["page_range"] = (
                page_obj.paginator.get_elided_page_range(
                    page_obj.number,
                    on_each_side=1,
                    on_ends=2,
                )
            )
            context["comments_count"] = page_obj.paginator.count
        else:
            context["comments_count"] = 0

        comments_queryset = self.get_queryset()

        context["approved_count"] = comments_queryset.filter(
            status="approved"
        ).count()

        context["pending_count"] = comments_queryset.filter(
            status="pending"
        ).count()

        context["discussion_count"] = (
            comments_queryset.values("object_id").distinct().count()
        )

        return context


# =========================================================
# MY RATINGS
# =========================================================
class MyRatings(
    LoginRequiredMixin,
    AccountSidebarContextMixin,
    ListView,
):
    template_name = "registration/my-ratings.html"
    context_object_name = "ratings"
    sidebar_active_page = "ratings"
    paginate_by = 20

    def get_queryset(self):
        return (
            UserMovieRating.objects
            .filter(
                user=self.request.user,
                movie__is_published=True,
            )
            .select_related("movie")
            .order_by("-updated", "-id")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        user_ratings = UserMovieRating.objects.filter(
            user=self.request.user,
            movie__is_published=True,
        )

        context["ratings_count"] = user_ratings.count()

        average = user_ratings.aggregate(
            average=Avg("rating")
        )["average"]

        context["average_rating"] = (
            round(average, 1)
            if average is not None
            else None
        )

        page_obj = context.get("page_obj")

        if page_obj:
            context["page_range"] = (
                page_obj.paginator.get_elided_page_range(
                    page_obj.number,
                    on_each_side=1,
                    on_ends=2,
                )
            )

        return context


# =========================================================
# PROFILE
# =========================================================

class Profile(
    LoginRequiredMixin,
    AccountSidebarContextMixin,
    UpdateView,
):
    sidebar_active_page = "profile"
    model = User
    template_name = "registration/profile.html"
    form_class = ProfileForm
    success_url = reverse_lazy("account:profile")

    def get_object(self, queryset=None):
        # Users can edit only their own account.
        return self.request.user

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    # -----------------------------------------
    # PASSWORD CHANGE FORM
    # -----------------------------------------
    def get_password_form(self, data=None):
        return PasswordChangeForm(
            user=self.request.user,
            data=data,
        )

    # -----------------------------------------
    # PAGE CONTEXT
    # -----------------------------------------
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Profile photo upload form
        if "photo_form" not in context:
            context["photo_form"] = ProfilePhotoUploadForm()

        # User's photo gallery
        context["profile_photos"] = (
            ProfilePhoto.objects
            .filter(user=self.request.user)
            .order_by("-created_at")
        )

        # Currently selected profile photo
        context["selected_profile_photo"] = (
            self.request.user.profile_photo
        )

        # Password change form
        if "password_form" not in context:
            context["password_form"] = self.get_password_form()

        context.setdefault("show_password_form", False)

        return context

    # -----------------------------------------
    # HANDLE ALL PROFILE PAGE FORMS
    # -----------------------------------------
    def post(self, request, *args, **kwargs):
        self.object = self.get_object()

        # -----------------------------------------
        # CHANGE PASSWORD
        # -----------------------------------------
        if "change_password" in request.POST:
            password_form = self.get_password_form(
                data=request.POST
            )

            if password_form.is_valid():
                user = password_form.save()

                # Keep the user logged in.
                update_session_auth_hash(request, user)

                messages.success(
                    request,
                    "Your password has been changed successfully.",
                )

                return redirect("account:profile")

            # Keep the password form open when validation fails.
            context = self.get_context_data(
                password_form=password_form,
                show_password_form=True,
            )

            return self.render_to_response(context)

        # -----------------------------------------
        # UPLOAD A PROFILE PHOTO
        # -----------------------------------------
        if "upload_photo" in request.POST:
            photo_form = ProfilePhotoUploadForm(
                request.POST,
                request.FILES,
            )

            if photo_form.is_valid():
                photo = ProfilePhoto.objects.create(
                    user=request.user,
                    image=photo_form.cleaned_data["image"],
                )

                request.user.profile_photo = photo
                request.user.save(
                    update_fields=["profile_photo"]
                )

                messages.success(
                    request,
                    "Your profile photo has been uploaded successfully.",
                )

                return redirect("account:profile")

            profile_form = self.get_form_class()(
                instance=self.object,
                user=request.user,
            )

            context = self.get_context_data(
                form=profile_form,
                photo_form=photo_form,
            )

            return self.render_to_response(context)

        # -----------------------------------------
        # SELECT A PHOTO FROM THE GALLERY
        # -----------------------------------------
        if "select_photo" in request.POST:
            photo_id = request.POST.get("photo_id")

            if not photo_id or not photo_id.isdigit():
                messages.error(
                    request,
                    "Please select a valid photo.",
                )
                return redirect("account:profile")

            photo = get_object_or_404(
                ProfilePhoto,
                pk=int(photo_id),
                user=request.user,
            )

            request.user.profile_photo = photo
            request.user.save(
                update_fields=["profile_photo"]
            )

            messages.success(
                request,
                "Your profile photo has been updated.",
            )

            return redirect("account:profile")

        # -----------------------------------------
        # DELETE A PHOTO FROM THE GALLERY
        # -----------------------------------------
        if "delete_photo" in request.POST:
            photo_id = request.POST.get("photo_id")

            if not photo_id or not photo_id.isdigit():
                messages.error(
                    request,
                    "Please select a valid photo.",
                )
                return redirect("account:profile")

            photo = get_object_or_404(
                ProfilePhoto,
                pk=int(photo_id),
                user=request.user,
            )

            if request.user.profile_photo_id == photo.pk:
                request.user.profile_photo = None
                request.user.save(
                    update_fields=["profile_photo"]
                )

            photo.delete()

            messages.success(
                request,
                "The photo has been deleted successfully.",
            )

            return redirect("account:profile")

        # -----------------------------------------
        # UPDATE PROFILE INFORMATION
        # -----------------------------------------
        return super().post(request, *args, **kwargs)

# =========================================================
# MEMBERSHIP
# =========================================================

class Membership(LoginRequiredMixin, TemplateView):

    template_name = "registration/membership.html"
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if "photo_form" not in context:
            context["photo_form"] = ProfilePhotoUploadForm()

        context["profile_photos"] = (
            ProfilePhoto.objects
            .filter(user=self.request.user)
            .order_by("-created_at")
        )

        context["selected_profile_photo"] = (
            self.request.user.profile_photo
        )

        # Password change form
        if "password_form" not in context:
            context["password_form"] = self.get_password_form()

        context.setdefault("show_password_form", False)

        return context



# =========================================================
# SECURITY
# =========================================================


class Security(LoginRequiredMixin, TemplateView):
    template_name = "registration/security.html"

    def get_password_form(self, data=None):
        form = PasswordChangeForm(
            user=self.request.user,
            data=data,
        )

        form.fields["old_password"].widget.attrs.update({
            "class": "security-input",
            "autocomplete": "current-password",
            "placeholder": "Enter your current password",
        })

        form.fields["new_password1"].widget.attrs.update({
            "class": "security-input",
            "autocomplete": "new-password",
            "placeholder": "Enter your new password",
        })

        form.fields["new_password2"].widget.attrs.update({
            "class": "security-input",
            "autocomplete": "new-password",
            "placeholder": "Confirm your new password",
        })

        return form

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if "password_form" not in context:
            context["password_form"] = self.get_password_form()

        context["security_user"] = self.request.user

        # Show only the signed-in user's recent successful logins.
        context["login_history"] = LoginHistory.objects.filter(
            user=self.request.user
        ).order_by("-logged_in_at")[:10]

        context["email_verified"] = self.request.user.email_verified

        context["device_sessions"] = DeviceSession.objects.filter(
            user=self.request.user
        ).order_by("-last_activity")

        context["current_session_key"] = self.request.session.session_key

        return context

    def post(self, request, *args, **kwargs):
        form = self.get_password_form(data=request.POST)

        if form.is_valid():
            user = form.save()

            # Keep the user logged in after changing the password.
            update_session_auth_hash(request, user)

            messages.success(
                request,
                "Your password has been changed successfully.",
            )

            return redirect("account:security")

        context = self.get_context_data()
        context["password_form"] = form

        return self.render_to_response(context)

# =========================================================
# ACCOUNT SETTINGS
# =========================================================


class AccountSettings(LoginRequiredMixin, TemplateView):
    template_name = 'registration/settings.html'

    def get_settings_instance(self):
        preference, _ = AccountPreference.objects.get_or_create(
            user=self.request.user
        )
        return preference

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if 'form' not in context:
            context['form'] = AccountSettingsForm(
                instance=self.get_settings_instance()
            )

        return context

    def post(self, request, *args, **kwargs):
        preference = self.get_settings_instance()

        form = AccountSettingsForm(
            request.POST,
            instance=preference,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Your account settings have been successfully saved.',
            )

            return redirect('account:settings')

        context = self.get_context_data()
        context['form'] = form

        return self.render_to_response(context)


# =========================================================
# LOGIN
# =========================================================

class Login(LoginView):

    template_name = "registration/login.html"
    authentication_form = EmailLoginForm
    redirect_authenticated_user = False

    def get_success_url(self):

        return reverse_lazy(
            "account:dashboard"
        )

    def form_valid(self, form):

        # Let Django authenticate the user and establish the session first.
        response = super().form_valid(form)

        # This method runs only after a valid login form.
        remote_ip = self.request.META.get("REMOTE_ADDR")
        user_agent = self.request.META.get("HTTP_USER_AGENT", "")

        LoginHistory.objects.create(
            user=self.request.user,
            ip_address=remote_ip or None,
            user_agent=user_agent[:2000],
        )

        remember_me = form.cleaned_data.get(
            "remember_me",
            False
        )

        if remember_me:

            self.request.session.set_expiry(
                60 * 60 * 24 * 14
            )

        else:

            self.request.session.set_expiry(0)

        return response


# =========================================================
# REGISTER
# =========================================================

class Register(CreateView):

    form_class = SignupForm
    template_name = "registration/register.html"

    def form_valid(self, form):

        user = form.save(commit=False)

        user.is_active = False

        user.save()

        current_site = get_current_site(
            self.request
        )

        mail_subject = "Activate your Persian Oxygen account"

        message = render_to_string(
            "registration/activate_account.html",
            {
                "user": user,
                "domain": current_site.domain,
                "uid": urlsafe_base64_encode(
                    force_bytes(user.pk)
                ),
                "token": account_activation_token.make_token(
                    user
                ),
            }
        )

        to_email = form.cleaned_data.get("email")

        email = EmailMessage(
            mail_subject,
            message,
            to=[to_email]
        )

        email.send()

        return HttpResponse(
            "An activation link has been sent to your email."
            '<br><br>'
            '<a href="/login/">Login</a>'
        )


# =========================================================
# ACCOUNT ACTIVATION
# =========================================================

def activate(
    request,
    uidb64,
    token
):

    try:

        uid = force_str(
            urlsafe_base64_decode(uidb64)
        )

        user = User.objects.get(
            pk=uid
        )

    except (
        TypeError,
        ValueError,
        OverflowError,
        User.DoesNotExist
    ):

        user = None

    if (
        user is not None
        and account_activation_token.check_token(
            user,
            token
        )
    ):

        user.is_active = True
        user.email_verified = True
        user.save(update_fields=["is_active", "email_verified"])

        return HttpResponse(
            "Your account has been successfully activated."
            '<br><br>'
            '<a href="/login/">Login</a>'
        )

    return HttpResponse(
        "The activation link has expired."
        '<br><br>'
        '<a href="/register/">Try again</a>'
    )



@login_required
@require_POST
def revoke_other_sessions(request):
    current_session_key = request.session.session_key

    other_sessions = DeviceSession.objects.filter(
        user=request.user
    ).exclude(
        session_key=current_session_key
    )

    other_session_keys = list(
        other_sessions.values_list("session_key", flat=True)
    )

    # Invalidate the corresponding Django sessions.
    if other_session_keys:
        Session.objects.filter(
            session_key__in=other_session_keys
        ).delete()

        other_sessions.delete()

    messages.success(
        request,
        "Other recorded device sessions have been signed out.",
    )

    return redirect("account:security")


@login_required
@require_POST
def save_watch_progress(request):
    try:
        data = json.loads(request.body or "{}")

        movie_id = int(data.get("movie_id"))
        position = max(0, int(float(data.get("position", 0))))
        duration = max(0, int(float(data.get("duration", 0))))

    except (TypeError, ValueError, json.JSONDecodeError):
        return JsonResponse(
            {"ok": False, "error": "Invalid playback data."},
            status=400,
        )

    movie = get_object_or_404(
        Movie,
        pk=movie_id,
        is_published=True,
    )

    history, _ = WatchHistory.objects.get_or_create(
        user=request.user,
        movie=movie,
    )

    # Preserve an existing duration if the player doesn't provide one.
    if duration > 0:
        history.duration_seconds = duration

    if history.duration_seconds > 0:
        position = min(position, history.duration_seconds)

    history.position_seconds = position

    history.save(
        update_fields=[
            "position_seconds",
            "duration_seconds",
            "watched_at",
        ]
    )

    return JsonResponse({
        "ok": True,
        "position": history.position_seconds,
        "duration": history.duration_seconds,
        "progress": history.progress_percentage,
    })
    


# =========================================================
# WATCHLIST — CHECK STATUS
# =========================================================

@require_GET
def watchlist_status(request):
    """
    Return whether the current movie is in the signed-in
    user's Watchlist. Anonymous visitors always get False.
    """
    movie_id = request.GET.get("movie_id")

    if not movie_id or not movie_id.isdigit():
        return JsonResponse(
            {"ok": False, "error": "Invalid movie ID."},
            status=400,
        )

    is_saved = False

    if request.user.is_authenticated:
        is_saved = Watchlist.objects.filter(
            user=request.user,
            movie_id=int(movie_id),
            movie__is_published=True,
        ).exists()

    return JsonResponse({
        "ok": True,
        "in_watchlist": is_saved,
    })


# =========================================================
# WATCHLIST — TOGGLE MOVIE
# =========================================================

@login_required
@require_POST
def toggle_watchlist(request):
    """
    Add a published movie to the current user's Watchlist,
    or remove it if it is already saved.
    """
    try:
        if request.content_type == "application/json":
            data = json.loads(request.body or "{}")
            movie_id = int(data.get("movie_id"))
        else:
            movie_id = int(request.POST.get("movie_id", ""))

    except (TypeError, ValueError, json.JSONDecodeError):
        return JsonResponse(
            {"ok": False, "error": "Invalid movie ID."},
            status=400,
        )

    movie = get_object_or_404(
        Movie,
        pk=movie_id,
        is_published=True,
    )

    saved_item = Watchlist.objects.filter(
        user=request.user,
        movie=movie,
    ).first()

    if saved_item:
        saved_item.delete()
        in_watchlist = False
    else:
        Watchlist.objects.get_or_create(
            user=request.user,
            movie=movie,
        )
        in_watchlist = True

    return JsonResponse({
        "ok": True,
        "in_watchlist": in_watchlist,
        "watchlist_count": Watchlist.objects.filter(
            user=request.user
        ).count(),
        "message": (
            "Added to Watchlist."
            if in_watchlist
            else "Removed from Watchlist."
        ),
    })



# =========================================================
# FAVORITES — CHECK STATUS
# =========================================================

@require_GET
def favorite_status(request):
    movie_id = request.GET.get("movie_id")

    if not movie_id or not movie_id.isdigit():
        return JsonResponse(
            {"ok": False, "error": "Invalid movie ID."},
            status=400,
        )

    is_favorite = False

    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(
            user=request.user,
            movie_id=int(movie_id),
            movie__is_published=True,
        ).exists()

    return JsonResponse({
        "ok": True,
        "is_favorite": is_favorite,
    })


# =========================================================
# FAVORITES — TOGGLE MOVIE
# =========================================================

@login_required
@require_POST
def toggle_favorite(request):
    try:
        if request.content_type == "application/json":
            data = json.loads(request.body or "{}")
            movie_id = int(data.get("movie_id"))
        else:
            movie_id = int(request.POST.get("movie_id", ""))

    except (TypeError, ValueError, json.JSONDecodeError):
        return JsonResponse(
            {"ok": False, "error": "Invalid movie ID."},
            status=400,
        )

    movie = get_object_or_404(
        Movie,
        pk=movie_id,
        is_published=True,
    )

    existing = Favorite.objects.filter(
        user=request.user,
        movie=movie,
    ).first()

    if existing:
        existing.delete()
        is_favorite = False
    else:
        Favorite.objects.get_or_create(
            user=request.user,
            movie=movie,
        )
        is_favorite = True

    return JsonResponse({
        "ok": True,
        "is_favorite": is_favorite,
        "favorite_count": Favorite.objects.filter(
            user=request.user
        ).count(),
        "message": (
            "Added to Favorites."
            if is_favorite
            else "Removed from Favorites."
        ),
    })

