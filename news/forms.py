from django import forms
from django.forms.widgets import ClearableFileInput
from .models import News, NewsImage
from django_summernote.widgets import SummernoteWidget



# ✅ Custom widget that supports multiple files
class MultipleFileInput(ClearableFileInput):
    allow_multiple_selected = True


class NewsForm(forms.ModelForm):
    content = forms.CharField(
        label="Main Content",
        widget=SummernoteWidget(),  # ← this makes it Summernote
        required=False
    )

    class Meta:
        model = News
        fields = [
            'title',
            'category',
            'news_type',
            'content',          # ← Summernote field
            'video',
            'cover_image',
            'is_published',
            'is_featured',
        ]

        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'news_type': forms.Select(attrs={'class': 'form-control'}),
            'video': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'cover_image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        


class NewsImageForm(forms.ModelForm):

    class Meta:
        model = NewsImage

        fields = ['image', 'caption', 'order']

        widgets = {

            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),

            'caption': forms.TextInput(attrs={
                'class': 'form-control'
            }),

            'order': forms.NumberInput(attrs={
                'class': 'form-control'
            }),

        }
