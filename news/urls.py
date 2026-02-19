from django.urls import path
from .views import NewsListView, NewsDetailView, CategoryDetailView, NewsAdminDashboardView, NewsAdminListView, NewsAdminCreateView, NewsAdminUpdateView, NewsAdminDeleteView, delete_news_image

app_name = "news"

urlpatterns = [

    path("", NewsListView.as_view(), name="news_list"),
    path("<slug:slug>/", NewsDetailView.as_view(), name="news_detail"),
   
    path('category/<slug:slug>/', CategoryDetailView.as_view(), name='category_detail'),

    # Admin URLs
    path('admin/dashboard/', NewsAdminDashboardView.as_view(), name='admin_dashboard'),
    path('admin/news/', NewsAdminListView.as_view(), name='admin_news_list'),
    path('admin/news/create/', NewsAdminCreateView.as_view(), name='admin_news_create'),
    path('admin/news/<slug:slug>/edit/', NewsAdminUpdateView.as_view(), name='admin_news_edit'),
    path('admin/news/<slug:slug>/delete/', NewsAdminDeleteView.as_view(), name='admin_news_delete'),
    path('admin/image/<int:pk>/delete/', delete_news_image, name='delete_news_image'),

]
