# documents/urls.py

from django.urls import path
from . import views

app_name = 'documents'

urlpatterns = [
    # Public URLs
    path('', views.PublicDocumentListView.as_view(), name='document_list'),
    path('document/<slug:slug>/', views.DocumentDetailView.as_view(), name='document_detail'),
    path('category/<slug:slug>/', views.CategoryDetailView.as_view(), name='category_detail'),
    path('download/<slug:slug>/', views.download_document, name='download_document'),
    
    # Admin Dashboard URLs
    path('admin/dashboard/', views.DocumentAdminDashboardView.as_view(), name='admin_dashboard'),
    
    # Document Management
    path('admin/documents/', views.DocumentAdminListView.as_view(), name='admin_document_list'),
    path('admin/documents/upload/', views.DocumentAdminCreateView.as_view(), name='admin_document_create'),
    path('admin/documents/<slug:slug>/edit/', views.DocumentAdminUpdateView.as_view(), name='admin_document_edit'),
    path('admin/documents/<slug:slug>/delete/', views.DocumentAdminDeleteView.as_view(), name='admin_document_delete'),
    
    # Category Management
    path('admin/categories/', views.CategoryAdminListView.as_view(), name='admin_category_list'),
    path('admin/categories/create/', views.CategoryAdminCreateView.as_view(), name='admin_category_create'),
    path('admin/categories/<slug:slug>/edit/', views.CategoryAdminUpdateView.as_view(), name='admin_category_edit'),
    path('admin/categories/<slug:slug>/delete/', views.CategoryAdminDeleteView.as_view(), name='admin_category_delete'),
]