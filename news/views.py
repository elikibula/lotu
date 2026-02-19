# news/views.py

from django.views.generic import CreateView, ListView, DetailView, UpdateView, DeleteView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse_lazy
from django.db.models import Q, Count
from django.db import transaction
from django.shortcuts import redirect, get_object_or_404
from django.http import JsonResponse
from datetime import datetime, timedelta
from .models import News, NewsImage, Category
from .forms import NewsForm, NewsImageForm
from django.utils import timezone



# ══════════════════════════════════════════════════════════════
# ADMIN DASHBOARD VIEWS
# ══════════════════════════════════════════════════════════════

class NewsAdminDashboardView(LoginRequiredMixin, TemplateView):
    """Admin dashboard for news management"""
    template_name = 'news/admin/dashboard.html'
    login_url = '/accounts/login/'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Statistics
        context['total_news'] = News.objects.filter(author=self.request.user).count()
        context['published_news'] = News.objects.filter(author=self.request.user, is_published=True).count()
       
        # Recent news
        context['recent_news'] = News.objects.filter(
            author=self.request.user
        ).select_related('category').order_by('-created_at')[:10]
        
        # News by type
        context['news_by_type'] = News.objects.filter(
            author=self.request.user
        ).values('news_type').annotate(count=Count('id'))
        
        # Categories
        context['categories'] = Category.objects.annotate(
            news_count=Count('news')
        ).order_by('-news_count')[:5]
        
        return context


class NewsAdminListView(LoginRequiredMixin, ListView):
    """List all news for admin management"""
    model = News
    template_name = 'news/admin/news_list.html'
    context_object_name = 'news_list'
    paginate_by = 15
    login_url = '/accounts/login/'
    
    def get_queryset(self):
        # Show all news if staff, otherwise only user's news
        if self.request.user.is_staff:
            queryset = News.objects.all()
        else:
            queryset = News.objects.filter(author=self.request.user)
        
        queryset = queryset.select_related('author', 'category')
        
        # Search
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(content__icontains=search)
            )
        
        # Filter by status
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        # Filter by type
        news_type = self.request.GET.get('type')
        if news_type:
            queryset = queryset.filter(news_type=news_type)
        
        # Filter by category
        category = self.request.GET.get('category')
        if category:
            queryset = queryset.filter(category_id=category)
        
        return queryset.order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['search_query'] = self.request.GET.get('search', '')
        context['selected_status'] = self.request.GET.get('status', '')
        context['selected_type'] = self.request.GET.get('type', '')
        context['selected_category'] = self.request.GET.get('category', '')
        return context


class NewsAdminCreateView(LoginRequiredMixin, CreateView):
    model = News
    form_class = NewsForm
    template_name = 'news/admin/news_form.html'
    success_url = reverse_lazy('news:admin_news_list')
    login_url = '/accounts/login/'

    def form_valid(self, form):
        try:
            with transaction.atomic():

                form.instance.author = self.request.user

                # Set publish time
                if form.instance.is_published and not form.instance.created_at:
                    form.instance.created_at = timezone.now()

                response = super().form_valid(form)

                # FIX: use correct field name "image"
                images = self.request.FILES.getlist('image')

                for idx, image in enumerate(images):
                    NewsImage.objects.create(
                        news=self.object,
                        image=image,
                        order=idx
                    )

                # Auto set cover image for gallery
                if self.object.news_type == 'gallery':
                    if not self.object.cover_image and self.object.images.exists():
                        self.object.cover_image = self.object.images.first().image
                        self.object.save()

                messages.success(
                    self.request,
                    f'News "{self.object.title}" created successfully!'
                )

                return response

        except Exception as e:
            messages.error(self.request, f'Error: {str(e)}')
            return self.form_invalid(form)



class NewsAdminUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = News
    form_class = NewsForm
    template_name = 'news/admin/news_form.html'
    success_url = reverse_lazy('news:admin_news_list')
    login_url = '/accounts/login/'

    def test_func(self):
        news = self.get_object()
        return self.request.user == news.author or self.request.user.is_staff

    def form_valid(self, form):
        try:
            with transaction.atomic():

                if form.instance.is_published and not form.instance.created_at:
                    form.instance.created_at = timezone.now()

                response = super().form_valid(form)

                # FIX: use correct field name
                images = self.request.FILES.getlist('image')

                current_count = self.object.images.count()

                for idx, image in enumerate(images):
                    NewsImage.objects.create(
                        news=self.object,
                        image=image,
                        order=current_count + idx
                    )

                # Auto set cover image
                if self.object.news_type == 'gallery':
                    if not self.object.cover_image and self.object.images.exists():
                        self.object.cover_image = self.object.images.first().image
                        self.object.save()

                messages.success(
                    self.request,
                    f'News "{self.object.title}" updated successfully!'
                )

                return response

        except Exception as e:
            messages.error(self.request, f'Error: {str(e)}')
            return self.form_invalid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['existing_images'] = self.object.images.all()
        context['form_title'] = f'Edit: {self.object.title}'
        context['submit_text'] = 'Update Article'
        return context


class NewsAdminDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Delete news article"""
    model = News
    template_name = 'news/admin/news_confirm_delete.html'
    success_url = reverse_lazy('news:admin_news_list')
    login_url = '/accounts/login/'
    
    def test_func(self):
        news = self.get_object()
        return self.request.user == news.author or self.request.user.is_staff
    
    def delete(self, request, *args, **kwargs):
        news_title = self.get_object().title
        messages.success(request, f'News article "{news_title}" deleted successfully!')
        return super().delete(request, *args, **kwargs)


@login_required
def delete_news_image(request, pk):

    image = get_object_or_404(NewsImage, pk=pk)
    news = image.news

    if request.user == news.author or request.user.is_staff:

        image.delete()

        messages.success(request, "Image deleted successfully")

        return redirect('news:admin_news_edit', pk=news.pk)

    messages.error(request, "Permission denied")
    return redirect('news:admin_news_list')


# ══════════════════════════════════════════════════════════════
# PUBLIC VIEWS (Keep your existing views)
# ══════════════════════════════════════════════════════════════

class CategoryDetailView(DetailView):
    model = Category
    template_name = 'news/category_detail.html'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'
    context_object_name = 'category'


class NewsListView(ListView):
    model = News
    template_name = 'news/news_list.html'
    context_object_name = 'news_list'
    paginate_by = 10

    def get_queryset(self):
        queryset = News.objects.filter(is_published=True).select_related('author', 'category')
        
        # Search
        search_query = self.request.GET.get('search')
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) |
                Q(content__icontains=search_query)
            )
        
        # Filter by type
        news_type = self.request.GET.get('type')
        if news_type:
            queryset = queryset.filter(news_type=news_type)
        
        return queryset.order_by('-is_published', '-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        context['selected_type'] = self.request.GET.get('type', '')
        context['featured_news'] = News.objects.filter(is_published=True, is_featured=True)[:3]
        return context


class NewsDetailView(DetailView):
    model = News
    template_name = 'news/news_detail.html'
    context_object_name = 'news'
    
    def get_queryset(self):
        return News.objects.select_related('author', 'category').prefetch_related('images')
    
    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        # Increment views
        obj.views_count += 1
        obj.save(update_fields=['views_count'])
        return obj
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Related news
        context['related_news'] = News.objects.filter(
            is_published=True,
            news_type=self.object.news_type
        ).exclude(pk=self.object.pk).select_related('category')[:3]
        
        return context