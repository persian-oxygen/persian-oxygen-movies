from django.urls import path

from .views import (
    HomeView,
    HomeCollectionList,
    GenreCollectionList,
    MovieDetail,
    AboutContactView,
    ArticleList,
    ArticleDetail,
    ArticlePreview,
    CategoryList,
    SearchList,
    report_broken_link,
    submit_comment,
    notifications_api,
    MoviesList,
    TvShowsList,
    submit_movie_rating,
)

app_name = "blog"


urlpatterns = [

    path('', HomeView.as_view(), name='home'),
    path('about/', AboutContactView.as_view(), name='about_contact'),
    path('trending-movies/', HomeCollectionList.as_view(),{'section': 'trending-movies'}, name='trending_movies'),
    path('continue-watching/', HomeCollectionList.as_view(),{'section': 'continue-watching'}, name='continue_watching'),
    path('new-release-tv-shows/', HomeCollectionList.as_view(),{'section': 'new-release-tv-shows'}, name='new_release_tv_shows'),
    path('award-winning-films/', HomeCollectionList.as_view(),{'section': 'award-winning-films'}, name='award_winning_films'),
    path('tv-shows/', TvShowsList.as_view(), name='tv_shows'),
    path('movies/', MoviesList.as_view(), name='movies'),
    path('genre/<slug:slug>/', GenreCollectionList.as_view(), name='genre_collection'),
    path('movie/report-broken-link/', report_broken_link, name='report_broken_link'),
    path('movie/submit-comment/', submit_comment, name='submit_comment'),
    path('notifications/', notifications_api, name='notifications_api'),
    path('movie/rate/', submit_movie_rating, name='submit_movie_rating'),
    path('movie/<slug:slug>/', MovieDetail.as_view(), name='movie_detail'),
    path('search/', SearchList.as_view(), name='search'),
    path('search/page/<int:page>', SearchList.as_view(), name='search_page'),
]
