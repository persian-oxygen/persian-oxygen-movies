from django.db import models
from django.urls import reverse
from account.models import User
from django.utils.html import format_html
from django.utils import timezone
from extensions.utils import jalali_converter
from django.contrib.contenttypes.fields import GenericRelation
from comment.models import Comment
from django.utils.translation import gettext_lazy as _

# my managers
class ArticleManager(models.Manager):
	def published(self):
		return self.filter(status='p')


class CategoryManager(models.Manager):
	def active(self):
		return self.filter(status=True)


# Create your models here.
class IPAddress(models.Model):
	ip_address = models.GenericIPAddressField(verbose_name="آدرس آی‌پی")


class Category(models.Model):
	parent = models.ForeignKey('self', default=None, null=True, blank=True, on_delete=models.SET_NULL, related_name='children', verbose_name="زیردسته")
	title = models.CharField(max_length=200, verbose_name="عنوان دسته‌بندی")
	slug = models.SlugField(max_length=100, unique=True, verbose_name="آدرس دسته‌بندی")
	status = models.BooleanField(default=True, verbose_name="آیا نمایش داده شود؟")
	position = models.IntegerField(verbose_name="پوزیشن")

	class Meta:
		verbose_name = "دسته‌بندی"
		verbose_name_plural = "دسته‌بندی ها"
		ordering = ['parent__id', 'position']

	def __str__(self):
		return self.title

	objects = CategoryManager()


class Genre(models.Model):
    title_fa = models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True,
        verbose_name=_("Persian Title")
    )

    title_en = models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True,
        verbose_name=_("English Title")
    )

    slug = models.SlugField(
        max_length=200,
        unique=True,
        verbose_name=_("Slug")
    )

    status = models.BooleanField(
        default=True,
        verbose_name=_("Active")
    )

    class Meta:
        verbose_name = _("Genre")
        verbose_name_plural = _("Genres")
        ordering = ['title_en']

    def __str__(self):
        return self.title_en or self.title_fa or ""


class Cast(models.Model):
    movie = models.ForeignKey(
        'Movie',
        on_delete=models.CASCADE,
        related_name='cast_members',
        verbose_name="Movie"
    )

    character_name = models.CharField(
        max_length=200,
        verbose_name="Character Name"
    )

    actor_name = models.CharField(
        max_length=200,
        verbose_name="Actor Name"
    )

    actor_photo = models.ImageField(
        upload_to="movies/cast/",
        null=True,
        blank=True,
        verbose_name="Actor Photo"
    )

    order = models.PositiveIntegerField(
        default=0,
        verbose_name="Order"
    )

    class Meta:
        ordering = ['order', 'id']
        verbose_name = "Cast Member"
        verbose_name_plural = "Cast Members"

    def __str__(self):
        return f"{self.character_name} — {self.actor_name}"


class Director(models.Model):
    movie = models.ForeignKey(
        'Movie',
        on_delete=models.CASCADE,
        related_name='directors',
        verbose_name="Movie"
    )

    name = models.CharField(
        max_length=200,
        verbose_name="Director Name"
    )

    photo = models.ImageField(
        upload_to="movies/directors/",
        null=True,
        blank=True,
        verbose_name="Director Photo"
    )

    order = models.PositiveIntegerField(
        default=0,
        verbose_name="Order"
    )

    class Meta:
        ordering = ['order', 'id']
        verbose_name = "Director"
        verbose_name_plural = "Directors"

    def __str__(self):
        return self.name


class Creator(models.Model):
    movie = models.ForeignKey(
        'Movie',
        on_delete=models.CASCADE,
        related_name='creators',
        verbose_name="Movie"
    )

    name = models.CharField(
        max_length=200,
        verbose_name="Creator Name"
    )

    photo = models.ImageField(
        upload_to="movies/creators/",
        null=True,
        blank=True,
        verbose_name="Creator Photo"
    )

    order = models.PositiveIntegerField(
        default=0,
        verbose_name="Order"
    )

    class Meta:
        ordering = ['order', 'id']
        verbose_name = "Creator"
        verbose_name_plural = "Creators"

    def __str__(self):
        return self.name


class Movie(models.Model):
    CONTENT_TYPE_CHOICES = (
        ('movie', _('Movie')),
        ('series', _('TV Series')),
        ('anime', _('Anime')),
        ('animation', _('Animation')),
        ('tv_show', _('TV Show')),
        ('documentary', _('Documentary')),
        ('talk_show', _('Talk Show')),
    )

    title_fa = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        verbose_name="Persian Title "
    )

    title_en = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        verbose_name="English Title "
    )

    slug = models.SlugField(
        max_length=200,
        unique=True,
        verbose_name="Address"
    )

    description_fa = models.TextField(
        null=True,
        blank=True,
        verbose_name="Persian Description"
    )

    description_en = models.TextField(
        null=True,
        blank=True,
        verbose_name="English Description"
    )

    release_year = models.PositiveIntegerField(
        verbose_name="Year of Publication"
    )

    content_type = models.CharField(
        max_length=20,
        choices=CONTENT_TYPE_CHOICES,
        default='movie',
        verbose_name="Content Type"
    )

    genres = models.ManyToManyField(
        Genre,
        blank=True,
        related_name="movies",
        verbose_name="Genres"
    )

    AGE_RATING_CHOICES = (
        ('G', 'G'),
        ('PG', 'PG'),
        ('PG-13', 'PG-13'),
        ('R', 'R'),
        ('NC-17', 'NC-17'),
    )

    age_rating = models.CharField(
        max_length=10,
        choices=AGE_RATING_CHOICES,
        default='PG',
        verbose_name="Age Rating"
    )

    duration = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="Duration (minutes)"
    )

    
    COUNTRY_CHOICES = (
        ('Afghanistan', 'Afghanistan'),
        ('Albania', 'Albania'),
        ('Algeria', 'Algeria'),
        ('Argentina', 'Argentina'),
        ('Armenia', 'Armenia'),
        ('Australia', 'Australia'),
        ('Austria', 'Austria'),
        ('Azerbaijan', 'Azerbaijan'),
        ('Bangladesh', 'Bangladesh'),
        ('Belarus', 'Belarus'),
        ('Belgium', 'Belgium'),
        ('Brazil', 'Brazil'),
        ('Bulgaria', 'Bulgaria'),
        ('Cambodia', 'Cambodia'),
        ('Canada', 'Canada'),
        ('Chile', 'Chile'),
        ('China', 'China'),
        ('Colombia', 'Colombia'),
        ('Croatia', 'Croatia'),
        ('Cuba', 'Cuba'),
        ('Czech Republic', 'Czech Republic'),
        ('Denmark', 'Denmark'),
        ('Egypt', 'Egypt'),
        ('Estonia', 'Estonia'),
        ('Finland', 'Finland'),
        ('France', 'France'),
        ('Georgia', 'Georgia'),
        ('Germany', 'Germany'),
        ('Greece', 'Greece'),
        ('Hungary', 'Hungary'),
        ('Iceland', 'Iceland'),
        ('India', 'India'),
        ('Indonesia', 'Indonesia'),
        ('Iran', 'Iran'),
        ('Iraq', 'Iraq'),
        ('Ireland', 'Ireland'),
        ('Israel', 'Israel'),
        ('Italy', 'Italy'),
        ('Japan', 'Japan'),
        ('Jordan', 'Jordan'),
        ('Kazakhstan', 'Kazakhstan'),
        ('Kenya', 'Kenya'),
        ('South Korea', 'South Korea'),
        ('Latvia', 'Latvia'),
        ('Lebanon', 'Lebanon'),
        ('Lithuania', 'Lithuania'),
        ('Luxembourg', 'Luxembourg'),
        ('Malaysia', 'Malaysia'),
        ('Mexico', 'Mexico'),
        ('Monaco', 'Monaco'),
        ('Mongolia', 'Mongolia'),
        ('Morocco', 'Morocco'),
        ('Netherlands', 'Netherlands'),
        ('New Zealand', 'New Zealand'),
        ('Nigeria', 'Nigeria'),
        ('North Korea', 'North Korea'),
        ('Norway', 'Norway'),
        ('Pakistan', 'Pakistan'),
        ('Peru', 'Peru'),
        ('Philippines', 'Philippines'),
        ('Poland', 'Poland'),
        ('Portugal', 'Portugal'),
        ('Romania', 'Romania'),
        ('Russia', 'Russia'),
        ('Saudi Arabia', 'Saudi Arabia'),
        ('Serbia', 'Serbia'),
        ('Singapore', 'Singapore'),
        ('Slovakia', 'Slovakia'),
        ('Slovenia', 'Slovenia'),
        ('South Africa', 'South Africa'),
        ('Spain', 'Spain'),
        ('Sweden', 'Sweden'),
        ('Switzerland', 'Switzerland'),
        ('Taiwan', 'Taiwan'),
        ('Thailand', 'Thailand'),
        ('Tunisia', 'Tunisia'),
        ('Turkey', 'Turkey'),
        ('Ukraine', 'Ukraine'),
        ('United Arab Emirates', 'United Arab Emirates'),
        ('United Kingdom', 'United Kingdom'),
        ('United States', 'United States'),
        ('Uruguay', 'Uruguay'),
        ('Venezuela', 'Venezuela'),
        ('Vietnam', 'Vietnam'),
        ('Other', 'Other'),
    )

    country = models.CharField(
        max_length=100,
        choices=COUNTRY_CHOICES,
        null=True,
        blank=True,
        verbose_name="Country"
    )

    LANGUAGE_CHOICES = (
        ('Persian', 'Persian'),
        ('English', 'English'),
    )

    language = models.CharField(
        max_length=20,
        choices=LANGUAGE_CHOICES,
        null=True,
        blank=True,
        verbose_name="Language"
    )

    network = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        verbose_name="Network"
    )

    next_episode = models.DateField(
        null=True,
        blank=True,
        verbose_name="Next Episode"
    )

    end_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="End"
    )

    airing = models.DateField(
        null=True,
        blank=True,
        verbose_name="Airing"
    )

    STATUS_CHOICES = (
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('upcoming', 'Upcoming'),
        ('cancelled', 'Cancelled'),
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        null=True,
        blank=True,
        verbose_name="Status"
    )
    

    casts = models.TextField(
        null=True,
        blank=True,
        verbose_name="Casts"
    )

    creator = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        verbose_name="Creator"
    )

    director = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        verbose_name="Director"
    )

    poster = models.ImageField(
        upload_to="movies/posters/",
        verbose_name="Poster"
    )

    backdrop = models.ImageField(
        upload_to="movies/backdrops/",
        verbose_name="Background image"
    )

    demo_file = models.FileField(
        upload_to="movies/demos/",
        null=True,
        blank=True,
        verbose_name="Demo / Trailer"
    )

    rating = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        default=0,
        verbose_name="Score"
    )

    rating_count = models.PositiveIntegerField(
        default=0,
        verbose_name="Number of votes"
    )

    popularity_score = models.DecimalField(
        max_digits=5,
        decimal_places=1,
        default=0,
        verbose_name="Popularity Score"
    )

    is_award_winning = models.BooleanField(
        default=False,
        verbose_name="Award-Winning Film"
    )

    is_featured = models.BooleanField(
        default=False,
        verbose_name="Show in Hero"
    )

    is_published = models.BooleanField(
        default=True,
        verbose_name="Published"
    )

    created = models.DateTimeField(
        auto_now_add=True
    )

    updated = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        verbose_name = "Movie / Series"
        verbose_name_plural = "Movies and Series"
        ordering = ['-release_year', '-created']

    @property
    def formatted_duration(self):
        if not self.duration:
            return ""

        hours = self.duration // 60
        minutes = self.duration % 60

        if hours and minutes:
            return f"{hours}h {minutes}m"

        if hours:
            return f"{hours}h"

        return f"{minutes}m"

    def __str__(self):
        return self.title_en or self.title_fa or ""


class Article(models.Model):
	STATUS_CHOICES = (
		('d', 'پیش‌نویس'),		 # draft
		('p', "منتشر شده"),		 # publish
		('i', "در حال بررسی"),	 # investigation
		('b', "برگشت داده شده"), # back
	)
	author = models.ForeignKey(User, null=True, on_delete=models.SET_NULL, related_name='articles', verbose_name="نویسنده")
	title = models.CharField(max_length=200, verbose_name="عنوان مقاله")
	slug = models.SlugField(max_length=100, unique=True, verbose_name="آدرس مقاله")
	category = models.ManyToManyField(Category, verbose_name="دسته‌بندی", related_name="articles")
	description = models.TextField(verbose_name="محتوا")
	thumbnail = models.ImageField(upload_to="images", verbose_name="تصویر مقاله")
	publish = models.DateTimeField(default=timezone.now, verbose_name="زمان انتشار")
	created = models.DateTimeField(auto_now_add=True)
	updated = models.DateTimeField(auto_now=True)
	is_special = models.BooleanField(default=False, verbose_name="مقاله ویژه")
	status = models.CharField(max_length=1, choices=STATUS_CHOICES, verbose_name="وضعیت")
	comments = GenericRelation(Comment)
	hits = models.ManyToManyField(IPAddress, through="ArticleHit", blank=True, related_name="hits", verbose_name="بازدیدها")

	class Meta:
		verbose_name = "مقاله"
		verbose_name_plural = "مقالات"
		ordering = ['-publish']

	def __str__(self):
		return self.title

	def get_absolute_url(self):
		return reverse("account:home")

	def jpublish(self):
		return jalali_converter(self.publish)
	jpublish.short_description = "زمان انتشار"

	def thumbnail_tag(self):
		return format_html("<img width=100 height=75 style='border-radius: 5px;' src='{}'>".format(self.thumbnail.url))
	thumbnail_tag.short_description = "عکس"	

	def category_to_str(self):
		return "، ".join([category.title for category in self.category.active()])
	category_to_str.short_description = "دسته‌بندی"

	objects = ArticleManager()


class DownloadLink(models.Model):

    QUALITY_CHOICES = (
        ('2160p', '2160p / 4K'),
        ('1080p', '1080p / Full HD'),
        ('720p', '720p / HD'),
        ('576p', '576p'),
        ('480p', '480p'),
    )

    SOURCE_CHOICES = (
        ('WEB-DL', 'WEB-DL'),
        ('WEBRip', 'WEBRip'),
        ('BluRay', 'Blu-ray'),
        ('Remux', 'Remux'),
        ('HDTV', 'HDTV'),
    )

    ENCODER_CHOICES = (
        ('x264', 'x264 / H.264'),
        ('x265', 'x265 / H.265 / HEVC'),
        ('AV1', 'AV1'),
        ('VP9', 'VP9'),
    )

    movie = models.ForeignKey(
        'Movie',
        on_delete=models.CASCADE,
        related_name='download_links',
        verbose_name='Movie'
    )

    quality = models.CharField(
        max_length=20,
        choices=QUALITY_CHOICES,
        verbose_name='Quality'
    )

    source = models.CharField(
        max_length=20,
        choices=SOURCE_CHOICES,
        verbose_name='Source'
    )

    encoder = models.CharField(
        max_length=20,
        choices=ENCODER_CHOICES,
        verbose_name='Encoder'
    )

    # =====================================================
    # DIRECT LINK
    # =====================================================

    download_url = models.URLField(
        max_length=1000,
        blank=True,
        null=True,
        verbose_name='Direct Download URL'
    )

    # =====================================================
    # UPLOADED VIDEO
    # =====================================================

    video_file = models.FileField(
        upload_to='movies/videos/%Y/%m/',
        blank=True,
        null=True,
        verbose_name='Upload Video File'
    )

    # =====================================================
    # ONLINE STREAMING LINK
    # =====================================================

    streaming_url = models.URLField(
        max_length=1000,
        blank=True,
        null=True,
        verbose_name='Online Streaming URL'
    )

    # =====================================================
    # ORDER / STATUS
    # =====================================================

    order = models.PositiveIntegerField(
        default=0,
        verbose_name='Order'
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name='Active'
    )

    @property
    def uploaded_file_url(self):
        if self.video_file:
            return self.video_file.url

        return ''

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Download Link'
        verbose_name_plural = 'Download Links'

    def __str__(self):
        return f'{self.movie.title_en} - {self.quality} - {self.encoder}'


class ArticleHit(models.Model):
	article = models.ForeignKey(Article, on_delete=models.CASCADE)
	ip_address = models.ForeignKey(IPAddress, on_delete=models.CASCADE)
	created = models.DateTimeField(auto_now_add=True)


class BrokenLinkReport(models.Model):

    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('reviewed', 'Reviewed'),
        ('resolved', 'Resolved'),
    )

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='broken_link_reports',
        verbose_name='Movie / Series'
    )

    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='broken_link_reports',
        verbose_name='User'
    )

    message = models.TextField(
        verbose_name='Report Message'
    )

    page_url = models.URLField(
        max_length=2000,
        blank=True,
        verbose_name='Page URL'
    )

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name='IP Address'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='Status'
    )

    created = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Created'
    )

    updated = models.DateTimeField(
        auto_now=True,
        verbose_name='Updated'
    )

    class Meta:
        verbose_name = 'Broken Link Report'
        verbose_name_plural = 'Broken Link Reports'
        ordering = ['-created']

    def __str__(self):
        return f'{self.movie.title_en} — {self.status}'


class Comment(models.Model):

    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Movie / Series'
    )

    name = models.CharField(
        max_length=150,
        verbose_name='Name'
    )

    email = models.EmailField(
        verbose_name='Email'
    )

    message = models.TextField(
        verbose_name='Comment'
    )

    contains_spoiler = models.BooleanField(
        default=False,
        verbose_name='Contains Spoiler'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='Status'
    )

    created = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Created'
    )

    updated = models.DateTimeField(
        auto_now=True,
        verbose_name='Updated'
    )

    class Meta:
        verbose_name = 'Comment'
        verbose_name_plural = 'Comments'
        ordering = ['-created']

    def __str__(self):
        return f'{self.name} — {self.movie.title_en} — {self.status}'


class Notification(models.Model):

    TYPE_CHOICES = [
        ('movie', 'New Movie'),
        ('episode', 'New Episode'),
        ('series', 'New Series'),
        ('update', 'Content Update'),
        ('download', 'Download Update'),
        ('announcement', 'Site Announcement'),
    ]

    title = models.CharField(
        max_length=150,
        verbose_name='Title'
    )

    message = models.CharField(
        max_length=300,
        verbose_name='Message'
    )

    notification_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default='announcement',
        verbose_name='Notification Type'
    )

    created = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Created'
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name='Active'
    )

    class Meta:
        ordering = ['-created']
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'

    def __str__(self):
        return self.title


# =========================================================
# PERSIAN OXYGEN
# ABOUT US & CONTACT PAGE
# =========================================================


class AboutContactSettings(models.Model):
    """
    Main settings for the Persian Oxygen
    About Us & Contact page.
    """

    # -----------------------------------------------------
    # HERO
    # -----------------------------------------------------

    hero_title = models.CharField(
        max_length=200,
        default="Contact Us",
    )

    hero_subtitle = models.TextField(
        blank=True,
        default="We would love to hear from you.",
    )

    hero_description = models.TextField(
        blank=True,
    )

    hero_background = models.ImageField(
        upload_to="about_contact/hero/",
        blank=True,
        null=True,
    )

    # -----------------------------------------------------
    # CONTACT INFORMATION
    # -----------------------------------------------------

    phone = models.CharField(
        max_length=100,
        blank=True,
    )

    email = models.EmailField(
        blank=True,
    )

    address = models.TextField(
        blank=True,
    )

    # -----------------------------------------------------
    # CONTACT CARDS
    # -----------------------------------------------------

    phone_description = models.TextField(
        blank=True,
    )

    email_description = models.TextField(
        blank=True,
    )

    address_description = models.TextField(
        blank=True,
    )

    # -----------------------------------------------------
    # WORKING TIME
    # -----------------------------------------------------

    working_time_title = models.CharField(
        max_length=200,
        default="Our Working Time",
    )

    working_time_description = models.TextField(
        blank=True,
    )

    # -----------------------------------------------------
    # LOCATION
    # -----------------------------------------------------

    location_title = models.CharField(
        max_length=200,
        default="Location",
    )

    location_description = models.TextField(
        blank=True,
    )

    map_embed_url = models.URLField(
        blank=True,
        help_text="Paste the Google Maps embed URL here.",
    )

    # -----------------------------------------------------
    # CONTACT FORM
    # -----------------------------------------------------

    contact_form_title = models.CharField(
        max_length=200,
        default="Get In Touch!",
    )

    contact_form_description = models.TextField(
        blank=True,
    )

    contact_form_enabled = models.BooleanField(
        default=True,
    )

    # -----------------------------------------------------
    # FOOTER
    # -----------------------------------------------------

    footer_description = models.TextField(
        blank=True,
    )

    # -----------------------------------------------------
    # SOCIAL MEDIA
    # -----------------------------------------------------

    x_url = models.URLField(
        blank=True,
    )

    youtube_url = models.URLField(
        blank=True,
    )

    spotify_url = models.URLField(
        blank=True,
    )

    instagram_url = models.URLField(
        blank=True,
    )

    tiktok_url = models.URLField(
        blank=True,
    )

    # -----------------------------------------------------
    # STATUS / TIMESTAMPS
    # -----------------------------------------------------

    is_active = models.BooleanField(
        default=True,
    )

    created = models.DateTimeField(
        auto_now_add=True,
    )

    updated = models.DateTimeField(
        auto_now=True,
    )

    def save(self, *args, **kwargs):
        """
        Keep this model as a singleton.
        Only one AboutContactSettings record is allowed.
        """

        self.pk = 1
        super().save(*args, **kwargs)

    def __str__(self):
        return "Persian Oxygen - About & Contact Settings"

    class Meta:
        verbose_name = "About & Contact Settings"
        verbose_name_plural = "About & Contact Settings"


# =========================================================
# WORKING HOURS
# =========================================================

class AboutContactWorkHour(models.Model):
    """
    Working / update hours displayed on the
    About Us & Contact page.
    """

    DAY_CHOICES = [
        ("Monday", "Monday"),
        ("Tuesday", "Tuesday"),
        ("Wednesday", "Wednesday"),
        ("Thursday", "Thursday"),
        ("Friday", "Friday"),
        ("Saturday", "Saturday"),
        ("Sunday", "Sunday"),
    ]

    settings = models.ForeignKey(
        AboutContactSettings,
        on_delete=models.CASCADE,
        related_name="work_hours",
    )

    day = models.CharField(
        max_length=20,
        choices=DAY_CHOICES,
    )

    time = models.CharField(
        max_length=100,
        help_text="Example: 7:00 AM - 5:00 PM",
    )

    description = models.CharField(
        max_length=255,
        blank=True,
    )

    order = models.PositiveIntegerField(
        default=0,
    )

    is_active = models.BooleanField(
        default=True,
    )

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Work Hour"
        verbose_name_plural = "Work Hours"

    def __str__(self):
        return f"{self.day} - {self.time}"


# =========================================================
# FOOTER LINKS
# =========================================================

class AboutContactFooterLink(models.Model):
    """
    Navigation and Quick Link items used only by
    the About Us & Contact page footer.
    """

    SECTION_CHOICES = [
        ("navigation", "Navigation"),
        ("quick_links", "Quick Link"),
    ]

    settings = models.ForeignKey(
        AboutContactSettings,
        on_delete=models.CASCADE,
        related_name="footer_links",
    )

    section = models.CharField(
        max_length=30,
        choices=SECTION_CHOICES,
    )

    title = models.CharField(
        max_length=100,
    )

    url = models.CharField(
        max_length=500,
        help_text="Django URL, external URL, or #",
    )

    order = models.PositiveIntegerField(
        default=0,
    )

    is_active = models.BooleanField(
        default=True,
    )

    class Meta:
        ordering = ["section", "order", "id"]
        verbose_name = "Footer Link"
        verbose_name_plural = "Footer Links"

    def __str__(self):
        return f"{self.get_section_display()} - {self.title}"


# =========================================================
# CONTACT MESSAGES
# =========================================================
class AboutContactMessage(models.Model):
    name = models.CharField(
        max_length=150
    )

    email = models.EmailField()

    subject = models.CharField(
        max_length=250,
        blank=True
    )

    message = models.TextField()

    created = models.DateTimeField(
        auto_now_add=True
    )

    is_read = models.BooleanField(
        default=False
    )

    class Meta:
        ordering = ['-created']
        verbose_name = 'About Contact Message'
        verbose_name_plural = 'About Contact Messages'

    def __str__(self):
        return f"{self.name} - {self.subject or 'No Subject'}"

        
