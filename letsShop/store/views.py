from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Category, Product
import json

def home(request):
    """Home page showing all categories"""
    categories = Category.objects.all()
    return render(request, 'store/home.html', {'categories': categories})

def category_products(request, category_id):
    """Show products in a specific category"""
    category = get_object_or_404(Category, id=category_id)
    products = Product.objects.filter(category=category)
    
    # Pagination
    paginator = Paginator(products, 12)  # 12 products per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'store/category_products.html', {
        'category': category,
        'page_obj': page_obj,
        'products': page_obj
    })

def all_products(request):
    """Show all products regardless of category"""
    products = Product.objects.all()
    categories = Category.objects.all()
    
    # Pagination
    paginator = Paginator(products, 12)  # 12 products per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'store/all_products.html', {
        'page_obj': page_obj,
        'products': page_obj,
        'categories': categories
    })

def search_products(request):
    """Search products with optional price filtering in a single search bar"""
    import re
    query = request.GET.get('q', '')
    products = Product.objects.all()
    categories = Category.objects.none()

    if query:
        # Extract price filters
        match_between = re.search(r'between\s+(\d+)\s+and\s+(\d+)', query)
        match_under = re.search(r'under\s+(\d+)', query)
        match_above = re.search(r'above\s+(\d+)', query)

        # Clean the query to remove price-related words
        clean_query = query
        for match in [match_between, match_under, match_above]:
            if match:
                clean_query = clean_query.replace(match.group(0), '')

        # Start with base filters (name/description/category)
        product_filters = Q()
        if clean_query.strip():
            product_filters |= Q(name__icontains=clean_query.strip())
            product_filters |= Q(description__icontains=clean_query.strip())
            product_filters |= Q(category__name__icontains=clean_query.strip())

        # Add price filter
        if match_between:
            min_price = float(match_between.group(1))
            max_price = float(match_between.group(2))
            products = products.filter(price__gte=min_price, price__lte=max_price)
        elif match_under:
            max_price = float(match_under.group(1))
            products = products.filter(price__lte=max_price)
        elif match_above:
            min_price = float(match_above.group(1))
            products = products.filter(price__gte=min_price)

        # Apply name/category filter (if any)
        if product_filters:
            products = products.filter(product_filters)

        # For matching categories
        categories = Category.objects.filter(
            Q(name__icontains=clean_query.strip()) |
            Q(description__icontains=clean_query.strip())
        )

    # Pagination
    paginator = Paginator(products.distinct(), 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'store/search_results.html', {
        'query': query,
        'page_obj': page_obj,
        'products': page_obj,
        'categories': categories
    })
# API Views
@api_view(['GET'])
def api_categories(request):
    """API endpoint to get all categories"""
    categories = Category.objects.all()
    data = []
    for category in categories:
        data.append({
            'id': category.id,
            'name': category.name,
            'description': category.description,
            'short_description': category.get_short_description(),
            'image_url': category.image_url,
            'created_at': category.created_at,
            'updated_at': category.updated_at
        })
    return Response(data, status=status.HTTP_200_OK)

@api_view(['GET'])
def api_category_detail(request, category_name):
    """API endpoint to get category by name"""
    try:
        category = Category.objects.get(name__iexact=category_name)
        data = {
            'id': category.id,
            'name': category.name,
            'description': category.description,
            'image_url': category.image_url,
            'created_at': category.created_at,
            'updated_at': category.updated_at
        }
        return Response(data, status=status.HTTP_200_OK)
    except Category.DoesNotExist:
        return Response({'error': 'Category not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
def api_products(request):
    """API endpoint to get all products with pagination"""
    products = Product.objects.all()
    
    # Pagination
    page = int(request.GET.get('page', 1))
    page_size = int(request.GET.get('page_size', 12))
    start = (page - 1) * page_size
    end = start + page_size
    
    paginated_products = products[start:end]
    
    data = []
    for product in paginated_products:
        data.append({
            'id': product.id,
            'name': product.name,
            'description': product.description,
            'short_description': product.get_short_description(),
            'price': str(product.price),
            'quantity': product.quantity,
            'image_url': product.image_url,
            'category': product.category.name,
            'is_in_stock': product.is_in_stock,
            'created_at': product.created_at,
            'updated_at': product.updated_at
        })
    
    return Response({
        'products': data,
        'total': products.count(),
        'page': page,
        'page_size': page_size,
        'has_next': end < products.count(),
        'has_previous': page > 1
    }, status=status.HTTP_200_OK)

@api_view(['GET'])
def api_product_detail(request, product_name):
    """API endpoint to get product by name"""
    try:
        product = Product.objects.get(name__iexact=product_name)
        data = {
            'id': product.id,
            'name': product.name,
            'description': product.description,
            'price': str(product.price),
            'quantity': product.quantity,
            'image_url': product.image_url,
            'category': product.category.name,
            'is_in_stock': product.is_in_stock,
            'created_at': product.created_at,
            'updated_at': product.updated_at
        }
        return Response(data, status=status.HTTP_200_OK)
    except Product.DoesNotExist:
        return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
def api_category_products(request, category_name):
    """API endpoint to get products by category"""
    try:
        category = Category.objects.get(name__iexact=category_name)
        products = Product.objects.filter(category=category)
        
        # Pagination
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 12))
        start = (page - 1) * page_size
        end = start + page_size
        
        paginated_products = products[start:end]
        
        data = []
        for product in paginated_products:
            data.append({
                'id': product.id,
                'name': product.name,
                'description': product.description,
                'short_description': product.get_short_description(),
                'price': str(product.price),
                'quantity': product.quantity,
                'image_url': product.image_url,
                'is_in_stock': product.is_in_stock,
                'created_at': product.created_at,
                'updated_at': product.updated_at
            })
        
        return Response({
            'category': category.name,
            'products': data,
            'total': products.count(),
            'page': page,
            'page_size': page_size,
            'has_next': end < products.count(),
            'has_previous': page > 1
        }, status=status.HTTP_200_OK)
        
    except Category.DoesNotExist:
        return Response({'error': 'Category not found'}, status=status.HTTP_404_NOT_FOUND)

