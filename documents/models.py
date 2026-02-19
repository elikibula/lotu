# documents/models.py

from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils.text import slugify
import os

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Font Awesome icon class (e.g., fa-folder)")
    color = models.CharField(max_length=7, default='#3b82f6', help_text="Hex color code")
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    
    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('documents:category_detail', kwargs={'slug': self.slug})
    
    def document_count(self):
        return self.documents.filter(is_public=True).count()


class Document(models.Model):
    DOCUMENT_TYPE_CHOICES = [
        ('pdf', 'PDF Document'),
        ('word', 'Word Document'),
        ('excel', 'Excel Spreadsheet'),
        ('powerpoint', 'PowerPoint Presentation'),
        ('image', 'Image'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ]
    
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True, max_length=250)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='documents')
    
    # File
    file = models.FileField(upload_to='documents/%Y/%m/')
    file_size = models.BigIntegerField(default=0, help_text="File size in bytes")
    file_type = models.CharField(max_length=20, choices=DOCUMENT_TYPE_CHOICES, default='other')
    
    # Thumbnail for preview
    thumbnail = models.ImageField(upload_to='documents/thumbnails/', blank=True, null=True)
    
    # Meta
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, null=True, related_name='documents')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    is_public = models.BooleanField(default=False, help_text="Make document visible to public")
    is_featured = models.BooleanField(default=False, help_text="Feature on homepage")
    
    # SEO & Tags
    tags = models.CharField(max_length=200, blank=True, help_text="Comma-separated tags")
    
    # Timestamps
    upload_date = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)
    
    # Stats
    downloads = models.PositiveIntegerField(default=0)
    views = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['-upload_date']
        verbose_name_plural = "Documents"
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        
        # Auto-detect file type
        if self.file:
            ext = os.path.splitext(self.file.name)[1].lower()
            if ext in ['.pdf']:
                self.file_type = 'pdf'
            elif ext in ['.doc', '.docx']:
                self.file_type = 'word'
            elif ext in ['.xls', '.xlsx']:
                self.file_type = 'excel'
            elif ext in ['.ppt', '.pptx']:
                self.file_type = 'powerpoint'
            elif ext in ['.jpg', '.jpeg', '.png', '.gif']:
                self.file_type = 'image'
            
            # Get file size
            try:
                self.file_size = self.file.size
            except:
                pass
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('documents:document_detail', kwargs={'slug': self.slug})
    
    def get_file_extension(self):
        return os.path.splitext(self.file.name)[1].upper().replace('.', '')
    
    def get_file_size_display(self):
        """Return human-readable file size"""
        size = self.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    
    def get_icon_class(self):
        """Return Font Awesome icon class based on file type"""
        icons = {
            'pdf': 'fa-file-pdf text-red-600',
            'word': 'fa-file-word text-blue-600',
            'excel': 'fa-file-excel text-green-600',
            'powerpoint': 'fa-file-powerpoint text-orange-600',
            'image': 'fa-file-image text-purple-600',
            'other': 'fa-file text-gray-600',
        }
        return icons.get(self.file_type, 'fa-file text-gray-600')