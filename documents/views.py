# documents/views.py

from django.shortcuts import get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse_lazy
from django.db.models import Q, Count, Sum
from django.http import FileResponse, Http404
from datetime import datetime, timedelta
from .models import Category, Document
from .forms import DocumentForm, CategoryForm


# ══════════════════════════════════════════════════════════════
# ADMIN DASHBOARD VIEWS
# ══════════════════════════════════════════════════════════════

class DocumentAdminDashboardView(LoginRequiredMixin, TemplateView):
    """Admin dashboard for documents management"""
    template_name = 'documents/admin/dashboard.html'
    login_url = '/accounts/login/'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Statistics
        user_docs = Document.objects.filter(uploaded_by=self.request.user)
        context['total_documents'] = user_docs.count()
        context['published_documents'] = user_docs.filter(is_public=True).count()
        context['draft_documents'] = user_docs.filter(status='draft').count()
        context['total_downloads'] = user_docs.aggregate(total=Sum('downloads'))['total'] or 0
        context['total_views'] = user_docs.aggregate(total=Sum('views'))['total'] or 0
        
        # Calculate total storage used
        total_size = user_docs.aggregate(total=Sum('file_size'))['total'] or 0
        context['total_storage'] = self._format_bytes(total_size)
        
        # Recent documents
        context['recent_documents'] = user_docs.select_related('category').order_by('-upload_date')[:10]
        
        # Documents by type
        context['docs_by_type'] = user_docs.values('file_type').annotate(count=Count('id'))
        
        # Categories
        context['categories'] = Category.objects.annotate(
            doc_count=Count('documents')
        ).order_by('-doc_count')[:5]
        
        # Most downloaded
        context['top_downloads'] = user_docs.order_by('-downloads')[:5]
        
        return context
    
    def _format_bytes(self, bytes_value):
        """Convert bytes to human-readable format"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_value < 1024.0:
                return f"{bytes_value:.2f} {unit}"
            bytes_value /= 1024.0
        return f"{bytes_value:.2f} PB"


class DocumentAdminListView(LoginRequiredMixin, ListView):
    """List all documents for admin management"""
    model = Document
    template_name = 'documents/admin/document_list.html'
    context_object_name = 'documents'
    paginate_by = 20
    login_url = '/accounts/login/'
    
    def get_queryset(self):
        # Show all docs if staff, otherwise only user's docs
        if self.request.user.is_staff:
            queryset = Document.objects.all()
        else:
            queryset = Document.objects.filter(uploaded_by=self.request.user)
        
        queryset = queryset.select_related('uploaded_by', 'category')
        
        # Search
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(description__icontains=search) |
                Q(tags__icontains=search)
            )
        
        # Filter by status
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        # Filter by type
        file_type = self.request.GET.get('type')
        if file_type:
            queryset = queryset.filter(file_type=file_type)
        
        # Filter by category
        category = self.request.GET.get('category')
        if category:
            queryset = queryset.filter(category_id=category)
        
        return queryset.order_by('-upload_date')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['search_query'] = self.request.GET.get('search', '')
        context['selected_status'] = self.request.GET.get('status', '')
        context['selected_type'] = self.request.GET.get('type', '')
        context['selected_category'] = self.request.GET.get('category', '')
        return context


class DocumentAdminCreateView(LoginRequiredMixin, CreateView):
    """Upload new document"""
    model = Document
    form_class = DocumentForm
    template_name = 'documents/admin/document_form.html'
    success_url = reverse_lazy('documents:admin_document_list')
    login_url = '/accounts/login/'
    
    def form_valid(self, form):
        form.instance.uploaded_by = self.request.user
        
        # Set published_at if publishing
        if form.instance.is_public and not form.instance.published_at:
            form.instance.published_at = datetime.now()
        
        response = super().form_valid(form)
        
        messages.success(
            self.request,
            f'Document "{self.object.title}" uploaded successfully!'
        )
        return response
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_title'] = 'Upload Document'
        context['submit_text'] = 'Upload Document'
        return context


class DocumentAdminUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Update existing document"""
    model = Document
    form_class = DocumentForm
    template_name = 'documents/admin/document_form.html'
    success_url = reverse_lazy('documents:admin_document_list')
    login_url = '/accounts/login/'
    
    def test_func(self):
        doc = self.get_object()
        return self.request.user == doc.uploaded_by or self.request.user.is_staff
    
    def form_valid(self, form):
        # Set published_at if publishing for first time
        if form.instance.is_public and not form.instance.published_at:
            form.instance.published_at = datetime.now()
        
        response = super().form_valid(form)
        
        messages.success(
            self.request,
            f'Document "{self.object.title}" updated successfully!'
        )
        return response
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_title'] = f'Edit: {self.object.title}'
        context['submit_text'] = 'Update Document'
        return context


class DocumentAdminDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Delete document"""
    model = Document
    template_name = 'documents/admin/document_confirm_delete.html'
    success_url = reverse_lazy('documents:admin_document_list')
    login_url = '/accounts/login/'
    
    def test_func(self):
        doc = self.get_object()
        return self.request.user == doc.uploaded_by or self.request.user.is_staff
    
    def delete(self, request, *args, **kwargs):
        doc_title = self.get_object().title
        messages.success(request, f'Document "{doc_title}" deleted successfully!')
        return super().delete(request, *args, **kwargs)


# ══════════════════════════════════════════════════════════════
# CATEGORY MANAGEMENT VIEWS
# ══════════════════════════════════════════════════════════════

class CategoryAdminListView(LoginRequiredMixin, ListView):
    """Manage categories"""
    model = Category
    template_name = 'documents/admin/category_list.html'
    context_object_name = 'categories'
    login_url = '/accounts/login/'
    
    def get_queryset(self):
        return Category.objects.annotate(
            doc_count=Count('documents')
        ).order_by('name')


class CategoryAdminCreateView(LoginRequiredMixin, CreateView):
    """Create new category"""
    model = Category
    form_class = CategoryForm
    template_name = 'documents/admin/category_form.html'
    success_url = reverse_lazy('documents:admin_category_list')
    login_url = '/accounts/login/'
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'Category "{self.object.name}" created successfully!')
        return response


class CategoryAdminUpdateView(LoginRequiredMixin, UpdateView):
    """Update category"""
    model = Category
    form_class = CategoryForm
    template_name = 'documents/admin/category_form.html'
    success_url = reverse_lazy('documents:admin_category_list')
    login_url = '/accounts/login/'
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'Category "{self.object.name}" updated successfully!')
        return response


class CategoryAdminDeleteView(LoginRequiredMixin, DeleteView):
    """Delete category"""
    model = Category
    template_name = 'documents/admin/category_confirm_delete.html'
    success_url = reverse_lazy('documents:admin_category_list')
    login_url = '/accounts/login/'
    
    def delete(self, request, *args, **kwargs):
        cat_name = self.get_object().name
        messages.success(request, f'Category "{cat_name}" deleted successfully!')
        return super().delete(request, *args, **kwargs)


# ══════════════════════════════════════════════════════════════
# DOCUMENT DOWNLOAD
# ══════════════════════════════════════════════════════════════

@login_required
def download_document(request, slug):
    """Handle document download"""
    document = get_object_or_404(Document, slug=slug)
    
    # Increment download counter
    document.downloads += 1
    document.save(update_fields=['downloads'])
    
    # Serve file
    try:
        response = FileResponse(document.file.open('rb'))
        response['Content-Type'] = 'application/octet-stream'
        response['Content-Disposition'] = f'attachment; filename="{document.file.name}"'
        return response
    except Exception as e:
        messages.error(request, f'Error downloading file: {str(e)}')
        return redirect('documents:admin_document_list')


# ══════════════════════════════════════════════════════════════
# PUBLIC VIEWS (Keep your existing views)
# ══════════════════════════════════════════════════════════════

class PublicDocumentListView(ListView):
    model = Document
    template_name = 'documents/document_list.html'
    context_object_name = 'documents'
    paginate_by = 20
    
    def get_queryset(self):
        return Document.objects.filter(is_public=True).select_related('category', 'uploaded_by').order_by('-upload_date')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.annotate(
            doc_count=Count('documents', filter=Q(documents__is_public=True))
        ).filter(doc_count__gt=0)
        return context


class DocumentDetailView(DetailView):
    model = Document
    template_name = 'documents/document_detail.html'
    context_object_name = 'document'
    
    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        if not obj.is_public:
            raise Http404("Document not public")
        
        # Increment views
        obj.views += 1
        obj.save(update_fields=['views'])
        
        return obj
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Related documents
        context['related_documents'] = Document.objects.filter(
            is_public=True,
            category=self.object.category
        ).exclude(pk=self.object.pk)[:5]
        
        return context


class CategoryDetailView(DetailView):
    model = Category
    template_name = 'documents/category_detail.html'
    context_object_name = 'category'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['documents'] = self.object.documents.filter(is_public=True).order_by('-upload_date')
        return context