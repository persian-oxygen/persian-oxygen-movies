from django.contrib import admin
from django.urls import path, reverse
from django.http import HttpResponseRedirect
from django.shortcuts import render
from django.utils.html import format_html

from .models import (
    Article,
    Category,
    IPAddress,
    Genre,
    Movie,
    Cast,
    Director,
    Creator,
    DownloadLink,
    BrokenLinkReport,
    Comment,
    Notification,
    AboutContactSettings,
    AboutContactWorkHour,
    AboutContactFooterLink,
    AboutContactMessage,
)

from .demo_utils import create_movie_demo


# =========================================================
# ADMIN SITE
# =========================================================

admin.site.site_header = "Persian Oxygen — Site Management"
admin.site.site_title = "Persian Oxygen Admin"
admin.site.index_title = "Dashboard"


# =========================================================
# ARTICLE ACTIONS
# =========================================================

def make_published(modeladmin, request, queryset):
    rows_updated = queryset.update(status='p')

    if rows_updated == 1:
        message_bit = "منتشر شد."
    else:
        message_bit = "منتشر شدند."

    modeladmin.message_user(
        request,
        "{} مقاله {}".format(rows_updated, message_bit)
    )


make_published.short_description = "انتشار مقالات انتخاب شده"


def make_draft(modeladmin, request, queryset):
    rows_updated = queryset.update(status='d')

    if rows_updated == 1:
        message_bit = "پیش‌نویس شد."
    else:
        message_bit = "پیش‌نویس شدند."

    modeladmin.message_user(
        request,
        "{} مقاله {}".format(rows_updated, message_bit)
    )


make_draft.short_description = "پیش‌نویس شدن مقالات انتخاب شده"


# =========================================================
# CATEGORY
# =========================================================

class CategoryAdmin(admin.ModelAdmin):

    list_display = (
        'position',
        'title',
        'slug',
        'parent',
        'status',
    )

    list_filter = (
        'status',
    )

    search_fields = (
        'title',
        'slug',
    )

    prepopulated_fields = {
        'slug': ('title',),
    }


admin.site.register(Category, CategoryAdmin)


# =========================================================
# GENRE
# =========================================================

class GenreAdmin(admin.ModelAdmin):

    list_display = (
        'title_en',
        'title_fa',
        'slug',
        'status_badge',
    )

    list_display_links = (
        'title_en',
        'title_fa',
    )

    list_filter = (
        'status',
    )

    search_fields = (
        'title_en',
        'title_fa',
        'slug',
    )

    prepopulated_fields = {
        'slug': ('title_en',),
    }

    ordering = (
        'title_en',
    )

    list_per_page = 25

    fields = (
        'title_en',
        'title_fa',
        'slug',
        'status',
    )

    @admin.display(
        description='Status',
        boolean=True,
        ordering='status',
    )
    def status_badge(self, obj):
        return obj.status


admin.site.register(Genre, GenreAdmin)


# =========================================================
# CAST INLINE
# =========================================================

class CastInline(admin.TabularInline):

    model = Cast

    extra = 1

    fields = (
        'actor_photo',
        'character_name',
        'actor_name',
        'order',
    )


# =========================================================
# DOWNLOAD LINK INLINE
# =========================================================

class DownloadLinkInline(admin.TabularInline):

    model = DownloadLink

    extra = 1

    classes = (
        'wide',
    )

    verbose_name = "Download Link"
    verbose_name_plural = "Download Links"

    fields = (
        'quality',
        'source',
        'encoder',
        'download_url',
        'video_file',
        'streaming_url',
        'uploaded_file_url_display',
        'create_demo_button',
        'order',
        'is_active',
    )

    readonly_fields = (
        'uploaded_file_url_display',
        'create_demo_button',
    )

    @admin.display(
        description='Generated Download Link'
    )
    def uploaded_file_url_display(self, obj):

        if obj and obj.video_file:

            return format_html(
                '<div style="'
                'padding:8px 12px;'
                'background:#f5f5f5;'
                'border:1px solid #ddd;'
                'border-radius:6px;'
                'word-break:break-all;'
                '">'
                '<strong>Generated URL:</strong><br>'
                '{}'
                '</div>',
                obj.video_file.url
            )

        return 'No uploaded video'

    @admin.display(
        description='Demo'
    )
    def create_demo_button(self, obj):

        if not obj or not obj.pk:

            return format_html(
                '<span style="color:#999;">'
                'Save the video first'
                '</span>'
            )

        if not obj.video_file:

            return format_html(
                '<span style="color:#999;">'
                'No video'
                '</span>'
            )

        url = reverse(
            'admin:blog_movie_create_demo',
            args=[obj.pk]
        )

        return format_html(
            '<a href="{}" '
            'style="'
            'display:inline-block;'
            'padding:7px 12px;'
            'background:#8b5cf6;'
            'color:white;'
            'border-radius:6px;'
            'text-decoration:none;'
            'font-weight:600;'
            'white-space:nowrap;'
            '">'
            '🎬 Create Demo'
            '</a>',
            url
        )


# =========================================================
# DIRECTOR INLINE
# =========================================================

class DirectorInline(admin.TabularInline):

    model = Director

    extra = 1

    fields = (
        'photo',
        'name',
        'order',
    )


# =========================================================
# CREATOR INLINE
# =========================================================

class CreatorInline(admin.TabularInline):

    model = Creator

    extra = 1

    fields = (
        'photo',
        'name',
        'order',
    )


# =========================================================
# MOVIE ADMIN
# =========================================================

class MovieAdmin(admin.ModelAdmin):

    inlines = [
        CastInline,
        DirectorInline,
        CreatorInline,
        DownloadLinkInline,
    ]

    readonly_fields = (
        'demo_preview',
    )

    list_display = (
        'poster_preview',
        'title_en',
        'title_fa',
        'release_year',
        'content_type',
        'rating_display',
        'age_rating',
        'demo_status',
        'featured_display',
        'award_winning_display',
        'published_display',
    )

    list_display_links = (
        'poster_preview',
        'title_en',
    )

    list_filter = (
        'content_type',
        'release_year',
        'is_featured',
        'is_award_winning',
        'is_published',
        'genres',
    )

    search_fields = (
        'title_en',
        'title_fa',
        'description_en',
        'description_fa',
        'slug',
    )

    filter_horizontal = (
        'genres',
    )

    prepopulated_fields = {
        'slug': ('title_en',),
    }

    ordering = (
        '-release_year',
        '-created',
    )

    list_per_page = 25

    # -----------------------------------------------------
    # ADMIN CUSTOM CSS
    # -----------------------------------------------------

    class Media:
        css = {
            'all': (
                'blog/css/admin-download-links.css',
            )
        }

        js = (
            'blog/js/admin-download-links.js',
        )

    fieldsets = (
        (
            'Basic Information',
            {
                'fields': (
                    'title_en',
                    'title_fa',
                    'slug',
                    'content_type',
                    'release_year',
                    'age_rating',
                    'duration',
                )
            }
        ),

        (
            'Film Information',
            {
                'fields': (
                    'country',
                    'language',
                    'network',
                    'next_episode',
                    'end_date',
                    'airing',
                    'status',
                )
            }
        ),

        (
            'Descriptions',
            {
                'fields': (
                    'description_en',
                    'description_fa',
                )
            }
        ),

        (
            'People & Genres',
            {
                'fields': (
                    'creator',
                    'director',
                    'genres',
                )
            }
        ),

        (
            'Media',
            {
                'fields': (
                    'poster',
                    'backdrop',
                    'demo_file',
                    'demo_preview',
                )
            }
        ),

        (
            'Rating',
            {
                'fields': (
                    'rating',
                    'rating_count',
                    'popularity_score',
                )
            }
        ),

        (
            'Publishing',
            {
                'fields': (
                    'is_published',
                    'is_featured',
                    'is_award_winning',
                )
            }
        ),
    )

    # -----------------------------------------------------
    # CUSTOM ADMIN URL
    # -----------------------------------------------------

    def get_urls(self):

        urls = super().get_urls()

        custom_urls = [
            path(
                'create-demo/<int:download_id>/',
                self.admin_site.admin_view(
                    self.create_demo_view
                ),
                name='blog_movie_create_demo',
            ),
        ]

        return custom_urls + urls

    # -----------------------------------------------------
    # CREATE DEMO VIEW
    # -----------------------------------------------------

    def create_demo_view(self, request, download_id):

        try:

            download_link = (
                DownloadLink.objects
                .select_related('movie')
                .get(pk=download_id)
            )

        except DownloadLink.DoesNotExist:

            self.message_user(
                request,
                'Download link not found.',
                level='error',
            )

            return HttpResponseRedirect(
                reverse(
                    'admin:blog_movie_changelist'
                )
            )

        movie = download_link.movie

        if not download_link.video_file:

            self.message_user(
                request,
                'No uploaded video file was found for this Download Link.',
                level='error',
            )

            return HttpResponseRedirect(
                reverse(
                    'admin:blog_movie_change',
                    args=[movie.pk]
                )
            )

        # -------------------------------------------------
        # CONFIRMATION PAGE
        # -------------------------------------------------

        if request.method == 'GET':

            context = {
                **self.admin_site.each_context(request),
                'title': 'Create Demo',
                'movie': movie,
                'download_link': download_link,
                'opts': self.model._meta,
            }

            return render(
                request,
                'admin/blog/movie/create_demo.html',
                context,
            )

        # -------------------------------------------------
        # CREATE DEMO
        # -------------------------------------------------

        if request.method == 'POST':

            try:

                create_movie_demo(download_link)

                self.message_user(
                    request,
                    f'🎬 Demo for "{movie.title_en}" '
                    f'was created successfully.',
                    level='success',
                )

            except Exception as exc:

                self.message_user(
                    request,
                    f'Failed to create demo: {exc}',
                    level='error',
                )

            return HttpResponseRedirect(
                reverse(
                    'admin:blog_movie_change',
                    args=[movie.pk]
                )
            )

        return HttpResponseRedirect(
            reverse(
                'admin:blog_movie_change',
                args=[movie.pk]
            )
        )

    # -----------------------------------------------------
    # POSTER PREVIEW
    # -----------------------------------------------------

    @admin.display(
        description='Poster',
        ordering='title_en',
    )
    def poster_preview(self, obj):

        if obj.poster:

            return format_html(
                '<img src="{}" width="55" height="80" '
                'style="object-fit: cover; border-radius: 8px;">',
                obj.poster.url
            )

        return '-'

    # -----------------------------------------------------
    # RATING
    # -----------------------------------------------------

    @admin.display(
        description='Rating',
        ordering='rating',
    )
    def rating_display(self, obj):

        return format_html(
            '<strong>★ {}</strong>',
            obj.rating
        )

    # -----------------------------------------------------
    # DEMO STATUS
    # -----------------------------------------------------

    @admin.display(
        description='Demo',
        ordering='demo_file',
    )
    def demo_status(self, obj):

        if obj.demo_file:

            return format_html(
                '<span style="'
                'color:#16a34a;'
                'font-weight:600;'
                '">'
                '✓ Ready'
                '</span>'
            )

        return format_html(
            '<span style="'
            'color:#999;'
            '">'
            '—'
            '</span>'
        )

    # -----------------------------------------------------
    # DEMO PREVIEW IN MOVIE ADMIN
    # -----------------------------------------------------

    @admin.display(
        description='Demo Preview'
    )
    def demo_preview(self, obj):

        if not obj or not obj.demo_file:

            return format_html(
                '<span style="color:#999;">'
                'No demo has been generated yet.'
                '</span>'
            )

        return format_html(
            '<div style="'
            'padding:12px;'
            'background:#111827;'
            'border-radius:8px;'
            'max-width:600px;'
            '">'
            '<video '
            'controls '
            'preload="metadata" '
            'style="'
            'width:100%;'
            'max-width:560px;'
            'border-radius:6px;'
            '">'
            '<source src="{}" type="video/mp4">'
            'Your browser does not support the video tag.'
            '</video>'
            '<div style="'
            'margin-top:8px;'
            'color:#d1d5db;'
            'font-size:12px;'
            'word-break:break-all;'
            '">'
            '{}'
            '</div>'
            '</div>',
            obj.demo_file.url,
            obj.demo_file.name,
        )

    # -----------------------------------------------------
    # FEATURED
    # -----------------------------------------------------

    @admin.display(
        description='Featured',
        boolean=True,
        ordering='is_featured',
    )
    def featured_display(self, obj):

        return obj.is_featured

    # -----------------------------------------------------
    # AWARD-WINNING
    # -----------------------------------------------------

    @admin.display(
        description='Award-Winning',
        boolean=True,
        ordering='is_award_winning',
    )
    def award_winning_display(self, obj):

        return obj.is_award_winning

    # -----------------------------------------------------
    # PUBLISHED
    # -----------------------------------------------------

    @admin.display(
        description='Published',
        boolean=True,
        ordering='is_published',
    )
    def published_display(self, obj):

        return obj.is_published


# =========================================================
# BROKEN LINK REPORT
# =========================================================

@admin.register(BrokenLinkReport)
class BrokenLinkReportAdmin(admin.ModelAdmin):

    list_display = (
        'movie',
        'message_preview',
        'status',
        'user',
        'ip_address',
        'created',
    )

    list_display_links = (
        'movie',
        'message_preview',
    )

    list_filter = (
        'status',
        'created',
    )

    search_fields = (
        'movie__title_en',
        'movie__title_fa',
        'message',
        'ip_address',
        'page_url',
        'user__username',
    )

    readonly_fields = (
        'movie',
        'user',
        'message',
        'page_url',
        'ip_address',
        'created',
        'updated',
    )

    ordering = (
        '-created',
    )

    list_per_page = 25

    @admin.display(
        description='Report'
    )
    def message_preview(self, obj):

        if len(obj.message) > 80:
            return f'{obj.message[:80]}...'

        return obj.message


# =========================================================
# ARTICLE ADMIN
# =========================================================

class ArticleAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'thumbnail_tag',
        'slug',
        'author',
        'jpublish',
        'is_special',
        'status',
        'category_to_str',
    )

    list_filter = (
        'publish',
        'status',
        'author',
    )

    search_fields = (
        'title',
        'description',
    )

    prepopulated_fields = {
        'slug': ('title',),
    }

    ordering = [
        '-status',
        '-publish',
    ]

    actions = [
        make_published,
        make_draft,
    ]


admin.site.register(Article, ArticleAdmin)

admin.site.register(IPAddress)

admin.site.register(Movie, MovieAdmin)


# =========================================================
# COMMENT ADMIN
# =========================================================

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'movie',
        'contains_spoiler',
        'status',
        'created',
    )

    list_display_links = (
        'name',
    )

    list_filter = (
        'status',
        'contains_spoiler',
        'created',
    )

    search_fields = (
        'name',
        'email',
        'message',
        'movie__title_en',
        'movie__title_fa',
    )

    readonly_fields = (
        'movie',
        'name',
        'email',
        'message',
        'contains_spoiler',
        'created',
        'updated',
    )

    ordering = (
        '-created',
    )

    list_per_page = 25


# =========================================================
# NOTIFICATION ADMIN
# =========================================================

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'notification_type',
        'created',
        'is_active',
    )

    list_display_links = (
        'title',
    )

    list_filter = (
        'notification_type',
        'is_active',
        'created',
    )

    search_fields = (
        'title',
        'message',
    )

    ordering = (
        '-created',
    )

    list_per_page = 25

    fieldsets = (
        (
            'Notification',
            {
                'fields': (
                    'title',
                    'message',
                    'notification_type',
                    'is_active',
                )
            }
        ),
    )


# =========================================================
# =========================================================
# PERSIAN OXYGEN
# ABOUT US & CONTACT ADMIN
# =========================================================
# =========================================================


# =========================================================
# WORK HOURS INLINE
# =========================================================

class AboutContactWorkHourInline(admin.TabularInline):

    model = AboutContactWorkHour

    extra = 1

    fields = (
        'day',
        'time',
        'description',
        'order',
        'is_active',
    )

    ordering = (
        'order',
        'id',
    )


# =========================================================
# FOOTER LINKS INLINE
# =========================================================

class AboutContactFooterLinkInline(admin.TabularInline):

    model = AboutContactFooterLink

    extra = 1

    fields = (
        'section',
        'title',
        'url',
        'order',
        'is_active',
    )

    ordering = (
        'section',
        'order',
        'id',
    )


# =========================================================
# ABOUT & CONTACT SETTINGS ADMIN
# =========================================================

@admin.register(AboutContactSettings)
class AboutContactSettingsAdmin(admin.ModelAdmin):

    inlines = [
        AboutContactWorkHourInline,
        AboutContactFooterLinkInline,
    ]

    list_display = (
        'hero_title',
        'phone',
        'email',
        'is_active',
        'updated',
    )

    list_display_links = (
        'hero_title',
    )

    list_filter = (
        'is_active',
    )

    search_fields = (
        'hero_title',
        'phone',
        'email',
        'address',
    )

    readonly_fields = (
        'created',
        'updated',
    )

    # -----------------------------------------------------
    # KEEP THIS MODEL SINGLETON
    # -----------------------------------------------------

    def has_add_permission(self, request):

        if AboutContactSettings.objects.exists():
            return False

        return super().has_add_permission(request)

    # -----------------------------------------------------
    # FIELDSETS
    # -----------------------------------------------------

    fieldsets = (

        (
            'Hero Section',
            {
                'classes': (
                    'collapse',
                ),
                'fields': (
                    'hero_title',
                    'hero_subtitle',
                    'hero_description',
                    'hero_background',
                ),
            },
        ),

        (
            'Contact Information',
            {
                'fields': (
                    'phone',
                    'phone_description',
                    'email',
                    'email_description',
                    'address',
                    'address_description',
                ),
            },
        ),

        (
            'Working Time Section',
            {
                'fields': (
                    'working_time_title',
                    'working_time_description',
                ),
            },
        ),

        (
            'Location',
            {
                'fields': (
                    'location_title',
                    'location_description',
                    'map_embed_url',
                ),
            },
        ),

        (
            'Contact Form',
            {
                'fields': (
                    'contact_form_title',
                    'contact_form_description',
                    'contact_form_enabled',
                ),
            },
        ),

        (
            'Footer',
            {
                'fields': (
                    'footer_description',
                ),
            },
        ),

        (
            'Social Media',
            {
                'fields': (
                    'x_url',
                    'youtube_url',
                    'spotify_url',
                    'instagram_url',
                    'tiktok_url',
                ),
            },
        ),

        (
            'Status',
            {
                'fields': (
                    'is_active',
                    'created',
                    'updated',
                ),
            },
        ),
    )


# =========================================================
# CONTACT MESSAGE ADMIN
# =========================================================

@admin.register(AboutContactMessage)
class AboutContactMessageAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'email',
        #'message_preview',
        'subject',
        'created',
        'is_read',
    )

    #list_display_links = (
    #    'name',
    #)

    list_filter = (
        'is_read',
        'created',
    )

    search_fields = (
        'name',
        'email',
        'subject',
        'message',
    )

    readonly_fields = (
        'name',
        'email',
        'message',
        'created',
    )

    ordering = (
        '-created',
    )
    
    ordering = (
        '-created',
    )

    list_editable = (
        'is_read',
    )

    list_per_page = 25

    fieldsets = (
        (
            'Contact Message',
            {
                'fields': (
                    'name',
                    'email',
                    'message',
                    'created',
                    'is_read',
                ),
            },
        ),
    )

    @admin.display(
        description='Message'
    )
    def message_preview(self, obj):

        if len(obj.message) > 70:
            return f'{obj.message[:70]}...'

        return obj.message

