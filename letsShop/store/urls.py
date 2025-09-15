from django.urls import path
from . import views

urlpatterns = [
    # Web views
    path('', views.home, name='home'),
    path('category/<int:category_id>/', views.category_products, name='category_products'),
    path('products/', views.all_products, name='all_products'),
    path('search/', views.search_products, name='search_products'),
    
    # API endpoints
    path('api/categories/', views.api_categories, name='api_categories'),
    path('api/category/<str:category_name>/', views.api_category_detail, name='api_category_detail'),
    path('api/products/', views.api_products, name='api_products'),
    path('api/product/<str:product_name>/', views.api_product_detail, name='api_product_detail'),
    path('api/category/<str:category_name>/products/', views.api_category_products, name='api_category_products'),
]

