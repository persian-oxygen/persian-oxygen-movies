from django.urls import path

from .views import (
    ArticleList,
    ArticleCreate,
    ArticleUpdate,
    ArticleDelete,

    Dashboard,
    AccountMovies,
    AccountSeries,
    AccountGenres,
    AccountSearch,

    Favorites,
    WatchlistView,
    History,
    MyComments,
    MyRatings,

    Profile,
    Membership,
    Security,
    AccountSettings,

    activate,
    revoke_other_sessions,
    save_watch_progress,
    watchlist_status,
    toggle_watchlist,

    favorite_status,
    toggle_favorite,

)


app_name = "account"


urlpatterns = [

    # =====================================================
    # DASHBOARD
    # =====================================================

    path(
        "",
        Dashboard.as_view(),
        name="dashboard"
    ),

    path(
        "dashboard/",
        Dashboard.as_view(),
        name="dashboard-page"
    ),


    # =====================================================
    # MAIN WEBSITE SECTIONS
    # =====================================================

    path(
        "movies/",
        AccountMovies.as_view(),
        name="movies"
    ),

    path(
        "series/",
        AccountSeries.as_view(),
        name="series"
    ),

    path(
        "genres/",
        AccountGenres.as_view(),
        name="genres"
    ),

    path(
        "search/",
        AccountSearch.as_view(),
        name="search"
    ),


    # =====================================================
    # PERSONAL LIBRARY
    # =====================================================

    path(
        "favorites/",
        Favorites.as_view(),
        name="favorites"
    ),

    path(
        "favorites/status/",
        favorite_status,
        name="favorite_status",
    ),

    path(
        "favorites/toggle/",
        toggle_favorite,
        name="toggle_favorite",
    ),

    path(
        "watchlist/",
        WatchlistView.as_view(),
        name="watchlist"
    ),

    path(
        "watchlist/status/",
        watchlist_status,
        name="watchlist_status",
    ),

    path(
        "watchlist/toggle/",
        toggle_watchlist,
        name="toggle_watchlist",
    ),

    path(
        "history/progress/",
        save_watch_progress,
        name="save_watch_progress",
    ),

    path(
        "history/",
        History.as_view(),
        name="history"
    ),

    path(
        "comments/",
        MyComments.as_view(),
        name="comments"
    ),

    path(
        "ratings/",
        MyRatings.as_view(),
        name="ratings"
    ),


    # =====================================================
    # ACCOUNT
    # =====================================================

    path(
        "profile/",
        Profile.as_view(),
        name="profile"
    ),

    path(
        "membership/",
        Membership.as_view(),
        name="membership"
    ),

    path(
        "security/",
        Security.as_view(),
        name="security"
    ),

    path(
        "settings/",
        AccountSettings.as_view(),
        name="settings"
    ),

    path(
        "security/revoke-other-sessions/",
        revoke_other_sessions,
        name="revoke_other_sessions",
    ),


    # =====================================================
    # ARTICLE MANAGEMENT
    # =====================================================

    path(
        "articles/",
        ArticleList.as_view(),
        name="articles"
    ),

    path(
        "article/create/",
        ArticleCreate.as_view(),
        name="article-create"
    ),

    path(
        "article/update/<int:pk>/",
        ArticleUpdate.as_view(),
        name="article-update"
    ),

    path(
        "article/delete/<int:pk>/",
        ArticleDelete.as_view(),
        name="article-delete"
    ),


    # =====================================================
    # ACCOUNT ACTIVATION
    # =====================================================

    path(
        "activate/<uidb64>/<token>/",
        activate,
        name="activate"
    ),
]

