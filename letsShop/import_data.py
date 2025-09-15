#!/usr/bin/env python3
"""
Data import script for letsShop! e-commerce website
Imports categories and products from JSON file into Django database
"""

import os
import sys
import django
import json
from pathlib import Path

# Add the project directory to Python path
project_dir = Path(__file__).resolve().parent
sys.path.append(str(project_dir))

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'letsShop.settings')
django.setup()

from store.models import Category, Product

def import_data():
    """Import categories and products from JSON file"""
    
    # Load JSON data
    json_file = project_dir / 'data' / 'categories_products.json'
    
    if not json_file.exists():
        print(f"Error: JSON file not found at {json_file}")
        return
    
    with open(json_file, 'r') as f:
        data = json.load(f)
    
    print("Starting data import...")
    
    # Clear existing data
    print("Clearing existing data...")
    Product.objects.all().delete()
    Category.objects.all().delete()
    
    # Import categories and products
    for category_data in data['categories']:
        print(f"Creating category: {category_data['name']}")
        
        # Create category
        category = Category.objects.create(
            name=category_data['name'],
            description=category_data['description'],
            image_url=category_data['image_url']
        )
        
        # Create products for this category
        products_created = 0
        for product_data in category_data['products']:
            Product.objects.create(
                category=category,
                name=product_data['name'],
                description=product_data['description'],
                price=product_data['price'],
                quantity=product_data['quantity'],
                image_url=product_data['image_url']
            )
            products_created += 1
        
        print(f"  Created {products_created} products for {category.name}")
    
    # Print summary
    total_categories = Category.objects.count()
    total_products = Product.objects.count()
    
    print(f"\nData import completed successfully!")
    print(f"Total categories created: {total_categories}")
    print(f"Total products created: {total_products}")
    
    # Print category summary
    print("\nCategory Summary:")
    for category in Category.objects.all():
        product_count = category.products.count()
        print(f"  {category.name}: {product_count} products")

if __name__ == '__main__':
    import_data()

