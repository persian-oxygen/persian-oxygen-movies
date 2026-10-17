import os
import uuid
from django.db import models
from django.utils import timezone
from django.contrib.auth.models import AbstractUser
from django.conf import settings


class User(AbstractUser):
    email = models.EmailField(
        unique=True,
        verbose_name='Email'
    )

    email_verified = models.BooleanField(
        default=False,
        verbose_name="Email Verified",
    )

    is_author = models.BooleanField(
        default=False,
        verbose_name="Author Status"
    )

    special_user = models.DateTimeField(
        default=timezone.now,
        verbose_name="Special User Until"
    )

    profile_photo = models.ForeignKey(
        "ProfilePhoto",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="selected_by_users",
        verbose_name="Profile Photo",
    )

    def is_special_user(self):
        return self.special_user > timezone.now()

    is_special_user.boolean = True
    is_special_user.short_description = "Special User"


# =========================================================
# FAVORITES
# =========================================================

class Favorite(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favorites'
    )

    movie = models.ForeignKey(
        'blog.Movie',
        on_delete=models.CASCADE,
        related_name='favorited_by'
    )

    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'movie'],
                name='unique_user_favorite'
            )
        ]

    def __str__(self):
        return f'{self.user.username} - {self.movie.title_en}'


def profile_photo_upload_to(instance, filename):
    extension = os.path.splitext(filename)[1].lower()
    unique_filename = f"{uuid.uuid4().hex}{extension}"

    return (
        f"profile_photos/"
        f"user_{instance.user_id}/"
        f"{unique_filename}"
    )


class ProfilePhoto(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile_photos",
        verbose_name="User",
    )

    image = models.ImageField(
        upload_to=profile_photo_upload_to,
        verbose_name="Image",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Upload Date",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Profile Photo"
        verbose_name_plural = "Profile Photos"

    def __str__(self):
        return f"{self.user.username} - {self.created_at:%Y-%m-%d}"

    def delete(self, *args, **kwargs):
        if self.image:
            self.image.storage.delete(self.image.name)

        return super().delete(*args, **kwargs)


# =========================================================
# WATCHLIST
# =========================================================

class Watchlist(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='watchlist'
    )

    movie = models.ForeignKey(
        'blog.Movie',
        on_delete=models.CASCADE,
        related_name='watchlisted_by'
    )

    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'movie'],
                name='unique_user_watchlist'
            )
        ]

    def __str__(self):
        return f'{self.user.username} - {self.movie.title_en}'


# =========================================================
# WATCH HISTORY
# =========================================================

class WatchHistory(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="watch_history",
    )

    movie = models.ForeignKey(
        "blog.Movie",
        on_delete=models.CASCADE,
        related_name="watched_by",
    )

    watched_at = models.DateTimeField(auto_now=True)

    # Current playback position, in seconds.
    position_seconds = models.PositiveIntegerField(default=0)

    # Total media duration, in seconds.
    duration_seconds = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-watched_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["user", "movie"],
                name="unique_user_watch_history",
            )
        ]

    @property
    def progress_percentage(self):
        if self.duration_seconds <= 0:
            return 0

        progress = (
            self.position_seconds / self.duration_seconds
        ) * 100

        return round(min(progress, 100), 1)

    def __str__(self):
        return f"{self.user.username} - {self.movie.title_en}"


# =========================================================
# USER MOVIE RATINGS
# =========================================================

class UserMovieRating(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='movie_ratings'
    )

    movie = models.ForeignKey(
        'blog.Movie',
        on_delete=models.CASCADE,
        related_name='user_ratings'
    )

    rating = models.PositiveSmallIntegerField(
        choices=[
            (1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5'),
            (6, '6'), (7, '7'), (8, '8'), (9, '9'), (10, '10'),
        ]
    )

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'movie'],
                name='unique_user_movie_rating'
            )
        ]

    def __str__(self):
        return f'{self.user.username} - {self.movie.title_en} - {self.rating}/10'


class AccountPreference(models.Model):
    LANGUAGE_CHOICES = [
        ('fa', 'Persian'),
        ('en', 'English'),
    ]

    QUALITY_CHOICES = [
        ('auto', 'Auto — Based on internet speed'),
        ('480p', '480p'),
        ('720p', '720p HD'),
        ('1080p', '1080p Full HD'),
        ('2160p', '2160p 4K'),
    ]

    SUBTITLE_CHOICES = [
        ('fa', 'Persian'),
        ('en', 'English'),
        ('none', 'بدون زیرنویس'),
    ]

    user = models.OneToOneField(
        'account.User',
        on_delete=models.CASCADE,
        related_name='account_preferences',
        verbose_name='User',
    )

    interface_language = models.CharField(
        max_length=5,
        choices=LANGUAGE_CHOICES,
        default='fa',
        verbose_name='User interface language',
    )

    preferred_quality = models.CharField(
        max_length=10,
        choices=QUALITY_CHOICES,
        default='auto',
        verbose_name='Default playback quality',
    )

    subtitle_language = models.CharField(
        max_length=5,
        choices=SUBTITLE_CHOICES,
        default='fa',
        verbose_name='Default subtitle language',
    )

    autoplay_trailers = models.BooleanField(
        default=False,
        verbose_name='Autoplay trailers',
    )

    autoplay_next_episode = models.BooleanField(
        default=False,
        verbose_name='Auto-play next episode',
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Last edit',
    )

    class Meta:
        verbose_name = 'Account Settings'
        verbose_name_plural = 'User Account Settings'

    def __str__(self):
        return f'Account settings — {self.user.username}'


# =========================================================
# LOGIN HISTORY
# =========================================================

class LoginHistory(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='login_history',
        verbose_name='User',
    )

    logged_in_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Login Time',
    )

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name='IP Address',
    )

    user_agent = models.TextField(
        blank=True,
        verbose_name='Browser / Device',
    )

    class Meta:
        ordering = ['-logged_in_at']
        verbose_name = 'Login History'
        verbose_name_plural = 'Login History'
        indexes = [
            models.Index(
                fields=['user', '-logged_in_at'],
                name='acct_login_user_time_idx',
            ),
        ]

    def __str__(self):
        return (
            f'{self.user.username} - '
            f'{self.logged_in_at:%Y-%m-%d %H:%M}'
        )



# =========================================================
# ACTIVE DEVICE SESSIONS
# =========================================================

class DeviceSession(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="device_sessions",
        verbose_name="User",
    )

    session_key = models.CharField(
        max_length=40,
        unique=True,
        db_index=True,
        verbose_name="Django Session Key",
    )

    created_at = models.DateTimeField(
        default=timezone.now,
        verbose_name="First Seen",
    )

    last_activity = models.DateTimeField(
        default=timezone.now,
        verbose_name="Last Activity",
    )

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name="IP Address",
    )

    user_agent = models.TextField(
        blank=True,
        verbose_name="Browser / Device",
    )

    class Meta:
        ordering = ["-last_activity"]
        verbose_name = "Device Session"
        verbose_name_plural = "Device Sessions"
        indexes = [
            models.Index(
                fields=["user", "-last_activity"],
                name="acct_device_user_time_idx",
            ),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.last_activity:%Y-%m-%d %H:%M}"

        