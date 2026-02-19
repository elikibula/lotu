from django.contrib import admin
from .models import Category, News, NewsImage, Comment


class NewsImageInline(admin.TabularInline):
    model = NewsImage
    extra = 3


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "author",
        "news_type",
        "category",
        "date_posted",
        "is_published",
        "is_featured",
    )

    list_filter = (
        "news_type",
        "category",
        "is_published",
        "is_featured",
    )

    search_fields = ("title", "content")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [NewsImageInline]
    ordering = ("-date_posted",)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}


admin.site.register(Comment)
