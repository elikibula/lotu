from django.contrib import admin
from .models import Category, Document

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'is_public', 'upload_date', 'uploaded_by']
    list_filter = ['category', 'is_public', 'upload_date']
    search_fields = ['title', 'description']