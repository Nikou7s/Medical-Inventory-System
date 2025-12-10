from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Sum
from .models import Product
from .serializers import ProductSerializer
from django.shortcuts import render

# --- 1. Product API (For Inventory Table) ---
def inventory_view(request):
    return render(request, 'inventory/inventory.html')

# In inventory/views.py

def dashboard_view(request):
    return render(request, 'inventory/dashboard.html')

@api_view(['GET', 'POST'])
def product_list(request):
    if request.method == 'GET':
        products = Product.objects.all()
        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# --- 2. Dashboard API (For Dashboard Stats) ---
@api_view(['GET'])
def dashboard_api(request):
    # Calculate simple stats
    total_products = Product.objects.count()
    
    # Calculate total stock (sum of all quantities)
    # If no products, result is None, so we use 'or 0' to make it 0
    total_stock = Product.objects.aggregate(Sum('stock_quantity'))['stock_quantity__sum'] or 0
    
    # Count how many items are low on stock (less than 10)
    # We use 'threshold_value' if you added it, otherwise hardcode 10
    low_stock_count = Product.objects.filter(stock_quantity__lte=10).count()
    
    # Count unique categories
    total_categories = Product.objects.values('category').distinct().count()

    data = {
        "sales": {
            "revenue": 25000, # Placeholder until you have an Orders model
            "count": 832,
        },
        "inventory": {
            "total_products": total_products,
            "hand_quantity": total_stock,
            "low_stock": low_stock_count,
            "categories": total_categories
        },
        "low_stock": [], # We can populate this list later
        "top_selling": []
    }
    
    return Response(data)