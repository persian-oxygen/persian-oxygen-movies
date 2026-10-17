from django.views.generic import ListView, DetailView
from account.models import User, UserMovieRating
from django.shortcuts import get_object_or_404
from django.db.models import (
    Q,
    Case,
    When,
    Value,
    IntegerField,
    CharField,
)
from django.db.models.functions import Cast as DbCast
from django.urls import reverse
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db import models
import json

from account.mixins import AuthorAccessMixin

from .models import (
    Article,
    Category,
    Movie,
    Genre,
    BrokenLinkReport,
    Notification,
    AboutContactSettings,
    AboutContactWorkHour,
    AboutContactFooterLink,
    AboutContactMessage,
)

from django.contrib.contenttypes.models import ContentType
from comment.models import Comment as AppComment


# =========================================================
# MOVIE SEARCH
# =========================================================

def get_movie_search_queryset(search):
    """
    Shared movie search logic.

    Searches in:
    - Persian title
    - English title
    - Actor names
    - Legacy cast field
    - Director names
    - Legacy director field
    - Release year
    """

    search = (search or '').strip()

    if not search:
        return Movie.objects.none()

    movies = Movie.objects.filter(
        is_published=True
    ).annotate(
        release_year_text=DbCast(
            'release_year',
            output_field=CharField()
        )
    )

    search_filter = (
        Q(title_fa__icontains=search)
        | Q(title_en__icontains=search)
        | Q(cast_members__actor_name__icontains=search)
        | Q(casts__icontains=search)
        | Q(directors__name__icontains=search)
        | Q(director__icontains=search)
    )

    # Year search
    if search.isdigit():
        try:
            year_value = int(search)

            search_filter |= Q(
                release_year_text__startswith=search
            )

        except (ValueError, TypeError):
            year_value = None
    else:
        year_value = None

    # Search relevance
    priority_conditions = [
        When(
            title_en__istartswith=search,
            then=Value(1)
        ),

        When(
            title_fa__istartswith=search,
            then=Value(1)
        ),

        When(
            title_en__icontains=search,
            then=Value(2)
        ),

        When(
            title_fa__icontains=search,
            then=Value(2)
        ),
    ]

    if year_value is not None:
        priority_conditions.append(
            When(
                release_year=year_value,
                then=Value(3)
            )
        )

    movies = (
        movies
        .filter(search_filter)
        .annotate(
            search_priority=Case(
                *priority_conditions,
                default=Value(4),
                output_field=IntegerField()
            )
        )
        .distinct()
        .order_by(
            'search_priority',
            '-rating',
            '-release_year',
            '-created'
        )
    )

    return movies


# =========================================================
# HOME
# =========================================================

class HomeView(ListView):

    template_name = 'blog/home.html'

    def get_queryset(self):

        return Movie.objects.filter(
            is_published=True
        )

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        # =====================================================
        # 1. HERO / FEATURED MOVIES
        # =====================================================

        context['featured_movies'] = Movie.objects.filter(
            is_published=True,
            is_featured=True
        ).order_by(
            '-created'
        )

        # =====================================================
        # 2. CONTINUE WATCHING
        # =====================================================

        # -----------------------------------------------------
        # فعلاً سیستم Continue Watching هنوز به progress
        # واقعی کاربر وصل نشده است.
        # -----------------------------------------------------

        continue_queryset = Movie.objects.none()

        context['continue_watching'] = (
            continue_queryset[:5]
        )

        context['continue_watching_count'] = (
            continue_queryset.count()
        )

        context['continue_watching_has_more'] = (
            context['continue_watching_count'] > 5
        )

        # =====================================================
        # 3. TRENDING MOVIES
        # =====================================================

        trending_queryset = Movie.objects.filter(
            is_published=True,
            content_type='movie'
        ).order_by(
            '-rating',
            '-rating_count',
            '-release_year',
            '-created'
        )

        context['trending_movies'] = (
            trending_queryset[:5]
        )

        context['trending_movies_count'] = (
            trending_queryset.count()
        )

        context['trending_movies_has_more'] = (
            context['trending_movies_count'] > 5
        )

        # =====================================================
        # 4. NEW RELEASE TV SHOWS
        # =====================================================

        new_release_queryset = Movie.objects.filter(
            is_published=True,
            content_type__in=[
                'series',
                'tv_show'
            ]
        ).order_by(
            '-release_year',
            '-created'
        )

        context['new_release_tv_shows'] = (
            new_release_queryset[:5]
        )

        context['new_release_tv_shows_count'] = (
            new_release_queryset.count()
        )

        context['new_release_tv_shows_has_more'] = (
            context['new_release_tv_shows_count'] > 5
        )

        # =====================================================
        # 5. POPULAR GENRES
        # =====================================================

        # =====================================================
        # 5. POPULAR GENRES
        # =====================================================

        context['popular_genres'] = (
            Genre.objects
            .filter(status=True)
            .annotate(
                published_movie_count=models.Count(
                    'movies',
                    filter=models.Q(movies__is_published=True),
                    distinct=True
                )
            )
            .order_by('-published_movie_count', 'title_en')
        )

        for genre in context['popular_genres']:
            genre.first_movie = (
                genre.movies
                .filter(is_published=True)
                .order_by('-release_year', '-created')
                .first()
            )

        # =====================================================
        # 6. AWARD-WINNING FILMS
        # =====================================================

        award_queryset = Movie.objects.filter(
            is_published=True,
            is_award_winning=True,
            content_type='movie'
        ).order_by(
            '-rating',
            '-rating_count',
            '-popularity_score',
            '-release_year',
            '-created'
        )

        context['award_winning_films'] = award_queryset[:5]

        context['award_winning_films_count'] = (
            award_queryset.count()
        )

        context['award_winning_films_has_more'] = (
            context['award_winning_films_count'] > 5
        )

        # -----------------------------------------------------
        # IMPORTANT:
        # Return the complete Home context to home.html
        # -----------------------------------------------------

        return context


# =========================================================
# HOME COLLECTION PAGES
# =========================================================

def build_collection_pagination(
    current_page,
    total_pages
):
    """
    Build dynamic pagination.

    There is NO maximum page limit.

    Examples:

    1 2 3 ... 8 9 10

    3 4 5 ... 8 9 10

    8 9 10 11 12
    """

    # -----------------------------------------------------
    # Always show page 1
    # -----------------------------------------------------

    if total_pages <= 1:
        return [1]

    # -----------------------------------------------------
    # Small number of pages
    # -----------------------------------------------------

    if total_pages <= 7:
        return list(
            range(
                1,
                total_pages + 1
            )
        )

    # -----------------------------------------------------
    # Beginning
    # -----------------------------------------------------

    if current_page <= 3:

        return [
            1,
            2,
            3,
            'ellipsis',
            total_pages - 2,
            total_pages - 1,
            total_pages,
        ]

    # -----------------------------------------------------
    # Middle
    # -----------------------------------------------------

    if current_page < total_pages - 2:

        return [
            current_page,
            current_page + 1,
            current_page + 2,
            'ellipsis',
            total_pages - 2,
            total_pages - 1,
            total_pages,
        ]

    # -----------------------------------------------------
    # End
    # -----------------------------------------------------

    return [
        total_pages - 4,
        total_pages - 3,
        total_pages - 2,
        total_pages - 1,
        total_pages,
    ]


class HomeCollectionList(ListView):

    template_name = 'blog/home_collection.html'

    context_object_name = 'collection_items'

    paginate_by = 20

    def get_section(self):

        return self.kwargs.get(
            'section'
        )

    def get_queryset(self):

        section = self.get_section()

        # =====================================================
        # TRENDING MOVIES
        # =====================================================

        if section == 'trending-movies':

            return Movie.objects.filter(
                is_published=True,
                content_type='movie'
            ).order_by(
                '-rating',
                '-rating_count',
                '-release_year',
                '-created'
            )

        # =====================================================
        # CONTINUE WATCHING
        # =====================================================

        if section == 'continue-watching':

            # -------------------------------------------------
            # فعلاً Continue Watching واقعی هنوز پیاده نشده.
            # بعداً اینجا بر اساس کاربر و progress ویدئو
            # پر خواهد شد.
            # -------------------------------------------------

            return Movie.objects.none()

        # =====================================================
        # NEW RELEASE TV SHOWS
        # =====================================================

        if section == 'new-release-tv-shows':

            return Movie.objects.filter(
                is_published=True,
                content_type__in=[
                    'series',
                    'tv_show'
                ]
            ).order_by(
                '-release_year',
                '-created'
            )

        # =====================================================
        # AWARD-WINNING FILMS
        # =====================================================

        if section == 'award-winning-films':

            return Movie.objects.filter(
                is_published=True,
                is_award_winning=True,
                content_type='movie'
            ).order_by(
                '-rating',
                '-rating_count',
                '-popularity_score',
                '-release_year',
                '-created'
            )

        # =====================================================
        # UNKNOWN SECTION
        # =====================================================

        return Movie.objects.none()

    def get_context_data(
        self,
        **kwargs
    ):

        context = super().get_context_data(
            **kwargs
        )

        section = self.get_section()

        page_obj = context.get(
            'page_obj'
        )

        # =====================================================
        # PAGE TITLE
        # =====================================================

        titles = {

            'trending-movies':
                'Trending Movies',

            'continue-watching':
                'Continue Watching',

            'new-release-tv-shows':
                'New Release TV Shows',

            'award-winning-films':
                'Award-Winning Films',
        }

        context['collection_title'] = (
            titles.get(
                section,
                'Movies'
            )
        )

        context['collection_section'] = (
            section
        )

        # =====================================================
        # PAGINATION
        # =====================================================

        if page_obj:

            current_page = (
                page_obj.number
            )

            total_pages = (
                page_obj.paginator.num_pages
            )

        else:

            current_page = 1
            total_pages = 1

        context['pagination_items'] = (
            build_collection_pagination(
                current_page,
                total_pages
            )
        )

        context['total_pages'] = (
            total_pages
        )

        return context


# =========================================================
# GENRE COLLECTION PAGE
# =========================================================


class GenreCollectionList(ListView):

    template_name = 'blog/genre_collection.html'

    context_object_name = 'genre_movies'

    paginate_by = 20

    def get_genre(self):

        if not hasattr(self, '_genre'):

            self._genre = get_object_or_404(
                Genre,
                slug=self.kwargs.get('slug'),
                status=True
            )

        return self._genre

    def get_queryset(self):

        genre = self.get_genre()

        return (
            Movie.objects
            .filter(
                genres__pk=genre.pk,
                is_published=True
            )
            .order_by(
                '-release_year',
                '-created'
            )
            .distinct()
        )

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        genre = self.get_genre()

        context['genre'] = genre

        page_obj = context.get('page_obj')

        if page_obj:

            current_page = page_obj.number
            total_pages = page_obj.paginator.num_pages

        else:

            current_page = 1
            total_pages = 1

        context['pagination_items'] = (
            build_collection_pagination(
                current_page,
                total_pages
            )
        )

        context['total_pages'] = total_pages

        return context


# =========================================================
# MOVIES PAGE
# =========================================================

class MoviesList(ListView):

    template_name = 'blog/movies.html'
    context_object_name = 'movies'

    def get_queryset(self):
        """
        Recommended for you:
        Show ALL published movies whose content type is Movie.
        """

        return Movie.objects.filter(
            is_published=True,
            content_type='movie'
        ).order_by(
            '-release_year',
            '-created'
        )

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        # =====================================================
        # MOVIES PAGE HERO
        # =====================================================
        #
        # The Movies page only uses actual Movies.
        # TV Shows, Anime, Documentary, etc. are excluded.
        #
        hero_movies = list(
            Movie.objects.filter(
                is_published=True,
                content_type='movie'
            )
            .order_by(
                '-release_year',
                '-created'
            )
        )

        # =====================================================
        # PREPARE HERO MOVIES
        # =====================================================

        for movie in hero_movies:

            movie.watch_online_url = ''

            for download in movie.download_links.all():

                if not download.is_active:
                    continue

                # Prefer streaming URL
                if download.streaming_url:
                    movie.watch_online_url = (
                        download.streaming_url
                    )
                    break

                # Otherwise use uploaded video file
                if download.video_file:
                    try:
                        movie.watch_online_url = (
                            download.video_file.url
                        )
                    except ValueError:
                        pass

                    if movie.watch_online_url:
                        break

        context['hero_movies'] = hero_movies

        # =====================================================
        # RECOMMENDED MOVIES
        # =====================================================

        context['recommended_movies'] = context['movies']

        return context


# =========================================================
# TV SHOWS PAGE
# =========================================================

class TvShowsList(ListView):

    template_name = 'blog/tv_shows.html'
    context_object_name = 'tv_shows'

    # 20 posters per page
    paginate_by = 20

    def get_queryset(self):

        # =====================================================
        # SHOW ALL PUBLISHED MOVIE RECORDS
        # =====================================================

        return Movie.objects.filter(
            is_published=True
        ).order_by(
            '-release_year',
            '-created'
        )

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        page_obj = context.get('page_obj')

        # =====================================================
        # PREPARE DEMO DATA
        # =====================================================

        if page_obj:

            for movie in page_obj.object_list:

                # -------------------------------------------------
                # DEFAULT VALUES
                # -------------------------------------------------

                movie.tv_demo_video_url = ''
                movie.tv_demo_backdrop_url = ''

                # -------------------------------------------------
                # BACKDROP
                # -------------------------------------------------

                if movie.backdrop:

                    movie.tv_demo_backdrop_url = (
                        movie.backdrop.url
                    )

                # -------------------------------------------------
                # VIDEO LINKS
                #
                # We support BOTH:
                #
                # 1. Uploaded video_file
                # 2. Online streaming_url
                #
                # Uploaded file has priority.
                # -------------------------------------------------

                quality_priority = {
                    '2160p': 1,
                    '1080p': 2,
                    '720p': 3,
                    '576p': 4,
                    '480p': 5,
                }

                video_links = [
                    link
                    for link in movie.download_links.all()
                    if link.is_active
                    and (
                        link.video_file
                        or link.streaming_url
                    )
                ]

                video_links.sort(
                    key=lambda link: (
                        quality_priority.get(
                            link.quality,
                            99
                        ),
                        link.order,
                        link.id
                    )
                )

                # -------------------------------------------------
                # SELECT BEST VIDEO
                # -------------------------------------------------

                if video_links:

                    selected_video = video_links[0]

                    # ---------------------------------------------
                    # Uploaded file first
                    # ---------------------------------------------

                    if selected_video.video_file:

                        movie.tv_demo_video_url = (
                            selected_video.video_file.url
                        )

                    # ---------------------------------------------
                    # If no uploaded file,
                    # use streaming URL
                    # ---------------------------------------------

                    elif selected_video.streaming_url:

                        movie.tv_demo_video_url = (
                            selected_video.streaming_url
                        )

        # =====================================================
        # PAGINATION
        # =====================================================

        if page_obj:

            current_page = page_obj.number

            total_pages = (
                page_obj.paginator.num_pages
            )

            # -------------------------------------------------
            # ONLY ONE PAGE
            # -------------------------------------------------

            if total_pages == 1:

                pagination_items = [1]

            # -------------------------------------------------
            # SMALL NUMBER OF PAGES
            # -------------------------------------------------

            elif total_pages <= 7:

                pagination_items = list(
                    range(
                        1,
                        total_pages + 1
                    )
                )

            # -------------------------------------------------
            # BEGINNING
            #
            # 1 2 3 ... 8 9 10
            # -------------------------------------------------

            elif current_page <= 3:

                pagination_items = [
                    1,
                    2,
                    3,
                    'ellipsis',
                    total_pages - 2,
                    total_pages - 1,
                    total_pages,
                ]

            # -------------------------------------------------
            # MIDDLE
            #
            # 3 4 5 ... 8 9 10
            # -------------------------------------------------

            elif current_page < total_pages - 2:

                pagination_items = [
                    current_page,
                    current_page + 1,
                    current_page + 2,
                    'ellipsis',
                    total_pages - 2,
                    total_pages - 1,
                    total_pages,
                ]

            # -------------------------------------------------
            # END
            # -------------------------------------------------

            else:

                pagination_items = [
                    total_pages - 4,
                    total_pages - 3,
                    total_pages - 2,
                    total_pages - 1,
                    total_pages,
                ]

        else:

            pagination_items = [1]

        context['pagination_items'] = (
            pagination_items
        )

        return context


# =========================================================
# MOVIE DETAIL
# =========================================================

class MovieDetail(DetailView):

    template_name = 'blog/movie_detail.html'

    def get_object(self):

        slug = self.kwargs.get('slug')

        return get_object_or_404(
            Movie.objects.filter(
                is_published=True
            ),
            slug=slug
        )

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        # =====================================================
        # PAGINATION
        # =====================================================

        page_obj = context.get('page_obj')

        if page_obj:

            current_page = page_obj.number
            total_pages = page_obj.paginator.num_pages

            if total_pages == 1:

                pagination_items = [1]

            elif total_pages <= 7:

                pagination_items = list(
                    range(1, total_pages + 1)
                )

            else:

                if current_page <= 3:

                    pagination_items = [
                        1,
                        2,
                        3,
                        'ellipsis',
                        total_pages - 2,
                        total_pages - 1,
                        total_pages,
                    ]

                elif current_page < total_pages - 2:

                    pagination_items = [
                        current_page,
                        current_page + 1,
                        current_page + 2,
                        'ellipsis',
                        total_pages - 2,
                        total_pages - 1,
                        total_pages,
                    ]

                else:

                    pagination_items = [
                        total_pages - 4,
                        total_pages - 3,
                        total_pages - 2,
                        total_pages - 1,
                        total_pages,
                    ]

        else:

            pagination_items = [1]

        context['pagination_items'] = pagination_items

        # =====================================================
        # APPROVED COMMENTS — CENTRAL COMMENT APP
        # =====================================================
        movie_content_type = ContentType.objects.get_for_model(
            self.object
        )

        comments = AppComment.objects.filter(
            content_type=movie_content_type,
            object_id=self.object.pk,
            status="approved",
            parent__isnull=True,
        ).order_by("-posted", "-id")

        context["comments"] = comments
        context["approved_comments_count"] = comments.count()

        # =====================================================
        # PERSONAL MOVIE RATING
        # =====================================================

        context['rating_options'] = range(1, 11)
        context['user_movie_rating'] = None
        

        if self.request.user.is_authenticated:
            context['user_movie_rating'] = UserMovieRating.objects.filter(
                user=self.request.user,
                movie=self.object,
            ).first()

        return context


class AboutContactView(DetailView):

    model = AboutContactSettings

    template_name = "blog/about_contact.html"

    context_object_name = "about"


    def get_object(self, queryset=None):

        about = AboutContactSettings.objects.filter(
            pk=1,
            is_active=True
        ).first()

        if about is None:

            about = (
                AboutContactSettings.objects
                .filter(is_active=True)
                .first()
            )

        if about is None:

            about = AboutContactSettings.objects.first()

        return about


    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        about = self.object

        context["work_hours"] = (
            about.work_hours.filter(
                is_active=True
            )
            if about
            else AboutContactWorkHour.objects.none()
        )

        context["footer_links"] = (
            about.footer_links.filter(
                is_active=True
            )
            if about
            else AboutContactFooterLink.objects.none()
        )

        return context


    def post(self, request, *args, **kwargs):

        # -----------------------------------------------------
        # GET THE ABOUT SETTINGS OBJECT
        # -----------------------------------------------------

        self.object = self.get_object()

        # -----------------------------------------------------
        # FORM DATA
        # -----------------------------------------------------

        name = (
            request.POST.get("name") or ""
        ).strip()

        email = (
            request.POST.get("email") or ""
        ).strip()

        subject = (
            request.POST.get("subject") or ""
        ).strip()

        message = (
            request.POST.get("message") or ""
        ).strip()


        # -----------------------------------------------------
        # VALIDATION
        # -----------------------------------------------------

        if not name:

            context = self.get_context_data(
                message_error="Please enter your name."
            )

            return self.render_to_response(context)


        if not email:

            context = self.get_context_data(
                message_error="Please enter your email."
            )

            return self.render_to_response(context)


        if not message:

            context = self.get_context_data(
                message_error="Please write your message."
            )

            return self.render_to_response(context)


        if len(name) > 150:

            context = self.get_context_data(
                message_error="Name is too long."
            )

            return self.render_to_response(context)


        if len(subject) > 250:

            context = self.get_context_data(
                message_error="Subject is too long."
            )

            return self.render_to_response(context)


        if len(message) > 5000:

            context = self.get_context_data(
                message_error="Message is too long."
            )

            return self.render_to_response(context)


        # -----------------------------------------------------
        # SAVE MESSAGE
        # -----------------------------------------------------

        AboutContactMessage.objects.create(

            name=name,

            email=email,

            subject=subject,

            message=message,

        )


        # -----------------------------------------------------
        # SUCCESS
        # -----------------------------------------------------

        context = self.get_context_data(

            message_success=(
                "Your message has been sent successfully."
            )

        )

        return self.render_to_response(context)


# =========================================================
# BROKEN LINK REPORT
# =========================================================

@require_POST
def report_broken_link(request):

    try:
        data = json.loads(request.body)

    except (json.JSONDecodeError, TypeError):

        return JsonResponse(
            {
                'success': False,
                'message': 'Invalid request.'
            },
            status=400
        )

    movie_id = data.get('movie_id')
    message = data.get('message', '').strip()
    page_url = data.get('page_url', '').strip()

    if not movie_id:

        return JsonResponse(
            {
                'success': False,
                'message': 'Movie was not specified.'
            },
            status=400
        )

    if not message:

        return JsonResponse(
            {
                'success': False,
                'message': 'Please describe the problem.'
            },
            status=400
        )

    if len(message) > 5000:

        return JsonResponse(
            {
                'success': False,
                'message': 'Report is too long.'
            },
            status=400
        )

    movie = get_object_or_404(
        Movie.objects.filter(
            is_published=True
        ),
        pk=movie_id
    )

    user = (
        request.user
        if request.user.is_authenticated
        else None
    )

    ip_address = request.META.get('REMOTE_ADDR')

    BrokenLinkReport.objects.create(
        movie=movie,
        user=user,
        message=message,
        page_url=page_url,
        ip_address=ip_address,
    )

    return JsonResponse(
        {
            'success': True,
            'message': 'Report submitted successfully.'
        }
    )


# =========================================================
# PERSONAL MOVIE RATING
# =========================================================

@require_POST
def submit_movie_rating(request):
    """
    Create or update the authenticated user's personal
    rating for a published movie.

    This does NOT modify Movie.rating, rating_count,
    or popularity_score.
    """

    if not request.user.is_authenticated:
        return JsonResponse(
            {
                'success': False,
                'message': 'Please log in to rate this title.',
            },
            status=401,
        )

    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, TypeError):
        return JsonResponse(
            {
                'success': False,
                'message': 'Invalid request.',
            },
            status=400,
        )

    movie_id = data.get('movie_id')
    rating_value = data.get('rating')

    if not movie_id:
        return JsonResponse(
            {
                'success': False,
                'message': 'Movie was not specified.',
            },
            status=400,
        )

    # Validate the rating without accepting decimals,
    # booleans, or values outside the 1–10 range.
    if (
        isinstance(rating_value, bool)
        or not isinstance(rating_value, (int, str))
        or not str(rating_value).isdigit()
    ):
        return JsonResponse(
            {
                'success': False,
                'message': 'Choose a rating from 1 to 10.',
            },
            status=400,
        )

    rating_value = int(rating_value)

    if not 1 <= rating_value <= 10:
        return JsonResponse(
            {
                'success': False,
                'message': 'Choose a rating from 1 to 10.',
            },
            status=400,
        )

    movie = get_object_or_404(
        Movie.objects.filter(is_published=True),
        pk=movie_id,
    )

    user_rating, created = UserMovieRating.objects.update_or_create(
        user=request.user,
        movie=movie,
        defaults={
            'rating': rating_value,
        },
    )

    return JsonResponse(
        {
            'success': True,
            'created': created,
            'rating': user_rating.rating,
            'message': (
                'Your rating has been saved.'
                if created
                else 'Your rating has been updated.'
            ),
        }
    )

# =========================================================
# COMMENTS
# =========================================================

@require_POST
def submit_comment(request):
    try:
        data = json.loads(request.body or "{}")
    except (json.JSONDecodeError, TypeError):
        return JsonResponse(
            {
                "success": False,
                "message": "Invalid request.",
            },
            status=400,
        )

    movie_id = data.get("movie_id")
    name = str(data.get("name") or "").strip()
    email = str(data.get("email") or "").strip()
    message = str(
        data.get("message") or data.get("comment") or ""
    ).strip()

    spoiler_value = data.get("contains_spoiler", False)
    contains_spoiler = (
        spoiler_value is True
        or str(spoiler_value).strip().lower()
        in {"true", "1", "yes", "on"}
    )

    if not movie_id:
        return JsonResponse(
            {"success": False, "message": "Movie was not specified."},
            status=400,
        )

    if not name:
        return JsonResponse(
            {"success": False, "message": "Please enter your name."},
            status=400,
        )

    if not email:
        return JsonResponse(
            {"success": False, "message": "Please enter your email."},
            status=400,
        )

    if len(name) > 150:
        return JsonResponse(
            {"success": False, "message": "Name is too long."},
            status=400,
        )

    if len(message) > 5000:
        return JsonResponse(
            {"success": False, "message": "Comment is too long."},
            status=400,
        )

    if not message:
        return JsonResponse(
            {"success": False, "message": "Please write your comment."},
            status=400,
        )

    movie = get_object_or_404(
        Movie.objects.filter(is_published=True),
        pk=movie_id,
    )

    movie_content_type = ContentType.objects.get_for_model(movie)

    AppComment.objects.create(
        content_type=movie_content_type,
        object_id=movie.pk,
        content=message,
        name=name,
        email=email,
        user=request.user if request.user.is_authenticated else None,
        contains_spoiler=contains_spoiler,
        status="pending",
    )

    return JsonResponse(
        {
            "success": True,
            "message": (
                "Your comment has been submitted "
                "and is awaiting moderation."
            ),
        }
    )


# =========================================================
# ARTICLE VIEWS
# =========================================================

class ArticleList(ListView):

    queryset = Article.objects.published()
    paginate_by = 5


class ArticleDetail(DetailView):

    def get_object(self):

        slug = self.kwargs.get('slug')

        article = get_object_or_404(
            Article.objects.published(),
            slug=slug
        )

        ip_address = self.request.user.ip_address

        if ip_address not in article.hits.all():
            article.hits.add(ip_address)

        return article


class ArticlePreview(
    AuthorAccessMixin,
    DetailView
):

    def get_object(self):

        pk = self.kwargs.get('pk')

        return get_object_or_404(
            Article,
            pk=pk
        )


class CategoryList(ListView):

    paginate_by = 5
    template_name = 'blog/category_list.html'

    def get_queryset(self):

        global category

        slug = self.kwargs.get('slug')

        category = get_object_or_404(
            Category.objects.active(),
            slug=slug
        )

        return category.articles.published()

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        context['category'] = category

        return context


class AuthorList(ListView):

    paginate_by = 5
    template_name = 'blog/author_list.html'

    def get_queryset(self):

        global author

        username = self.kwargs.get('username')

        author = get_object_or_404(
            User,
            username=username
        )

        return author.articles.published()

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        context['author'] = author

        return context


# =========================================================
# MOVIE SEARCH
# =========================================================

class SearchList(ListView):

    paginate_by = 12
    template_name = 'blog/search_list.html'

    def get(self, request, *args, **kwargs):

        # AJAX autocomplete request
        if request.GET.get('ajax') == '1':

            return self.ajax_search(request)

        return super().get(
            request,
            *args,
            **kwargs
        )

    def get_queryset(self):

        search = (
            self.request.GET.get('q') or ''
        ).strip()

        return get_movie_search_queryset(search)

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        context['search'] = (
            self.request.GET.get('q') or ''
        ).strip()

        return context

    def ajax_search(self, request):

        search = (
            request.GET.get('q') or ''
        ).strip()

        if not search:

            return JsonResponse(
                {
                    'success': True,
                    'results': []
                }
            )

        movies = get_movie_search_queryset(
            search
        )[:10]

        results = []

        for movie in movies:

            poster_url = ''

            try:

                if movie.poster:
                    poster_url = movie.poster.url

            except (ValueError, AttributeError):

                poster_url = ''

            results.append(
                {
                    'id': movie.id,

                    'slug': movie.slug,

                    'title_en': (
                        movie.title_en or ''
                    ),

                    'title_fa': (
                        movie.title_fa or ''
                    ),

                    'content_type': (
                        movie.get_content_type_display()
                    ),

                    'release_year': (
                        movie.release_year
                    ),

                    'rating': float(
                        movie.rating or 0
                    ),

                    'poster': poster_url,

                    'url': reverse(
                        'blog:movie_detail',
                        kwargs={
                            'slug': movie.slug
                        }
                    ),
                }
            )

        return JsonResponse(
            {
                'success': True,
                'results': results
            }
        )


# =========================================================
# NOTIFICATIONS
# =========================================================

def notifications_api(request):

    notifications = Notification.objects.filter(
        is_active=True
    ).order_by('-created')[:30]

    data = []

    for notification in notifications:

        data.append(
            {
                'id': notification.id,
                'title': notification.title,
                'message': notification.message,
                'type': notification.notification_type,
                'created': notification.created.isoformat(),
            }
        )

    return JsonResponse(
        {
            'success': True,
            'notifications': data,
        }
    )
