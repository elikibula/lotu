import uuid
from django.db import models
from django.conf import settings
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']

    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def total_news_count(self):
        return self.news.filter(is_published=True).count()
    
    def get_absolute_url(self):
        return reverse("news:category_detail", kwargs={"slug": self.slug})


class News(models.Model):

    ARTICLE = "article"
    GALLERY = "gallery"
    VIDEO = "video"

    NEWS_TYPE_CHOICES = [
        (ARTICLE, "Article"),
        (GALLERY, "Photo Gallery"),
        (VIDEO, "Video"),
    ]

    title = models.CharField(max_length=200)

    slug = models.SlugField(
        max_length=255,
        unique=True,
        blank=True
    )

    # ✅ CKEditor removed — using built-in TextField
    content = models.TextField(
        blank=True,
        null=True,
        help_text="Write the full news article here"
    )

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="news_posts"
    )

    cover_image = models.ImageField(
        upload_to="news/covers/",
        blank=True,
        null=True,
        help_text="Main image for the news article"
    )

    video = models.FileField(
        upload_to="news/videos/",
        blank=True,
        null=True,
        help_text="Upload video file (for video type news)"
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="news"
    )

    news_type = models.CharField(
        max_length=10,
        choices=NEWS_TYPE_CHOICES,
        default=ARTICLE
    )

    is_published = models.BooleanField(
        default=True,
        help_text="Check to publish this news article"
    )

    is_featured = models.BooleanField(
        default=False,
        help_text="Feature this article on homepage"
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)

    # ✅ fixed
    updated_at = models.DateTimeField(auto_now=True, blank=True, null=True)

    date_posted = models.DateTimeField(auto_now_add=True, blank=True, null=True)

    # Analytics
    views_count = models.PositiveIntegerField(
        default=0,
        editable=False
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "News Article"
        verbose_name_plural = "News Articles"

        indexes = [
            models.Index(fields=['-created_at', 'is_published']),
            models.Index(fields=['slug']),
            models.Index(fields=['category', '-created_at']),
            models.Index(fields=['news_type', '-created_at']),
        ]

    def __str__(self):
        return self.title

    def generate_unique_slug(self):
        base_slug = slugify(self.title)
        slug = base_slug
        counter = 1

        while News.objects.filter(slug=slug).exclude(pk=self.pk).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1

        return slug

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self.generate_unique_slug()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("news:news_detail", kwargs={"slug": self.slug})

    def increment_views(self):
        self.views_count += 1
        self.save(update_fields=['views_count'])

    @property
    def is_new(self):
        from datetime import timedelta
        from django.utils import timezone
        return self.created_at >= timezone.now() - timedelta(days=7)

    @property
    def reading_time(self):
        if self.content:
            words = len(self.content.split())
            return max(1, words // 200)
        return 0

    def get_related_news(self, limit=3):
        return News.objects.filter(
            category=self.category,
            is_published=True
        ).exclude(pk=self.pk).order_by('-created_at')[:limit]


class NewsImage(models.Model):

    news = models.ForeignKey(
        News,
        on_delete=models.CASCADE,
        related_name="images"
    )

    image = models.ImageField(
        upload_to="news/gallery/"
    )

    caption = models.CharField(
        max_length=255,
        blank=True
    )

    order = models.PositiveIntegerField(
        default=0,
        help_text="Display order"
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        blank=True,
        null=True
    )

    class Meta:
        ordering = ['order', '-uploaded_at']

    def __str__(self):
        return f"{self.news.title} - Image {self.order}"


class Comment(models.Model):

    news = models.ForeignKey(
        News,
        on_delete=models.CASCADE,
        related_name="comments"
    )

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="news_comments"
    )

    content = models.TextField()

    is_approved = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        blank=True,
        null=True
    )

    date_posted = models.DateTimeField(
        auto_now_add=True,
        blank=True,
        null=True
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Comment"
        verbose_name_plural = "Comments"

    def __str__(self):
        return f"{self.author} → {self.news.title[:50]}"
