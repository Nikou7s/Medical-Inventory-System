from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from django.http import HttpResponse # +++ Added for PDF response
from django.template.loader import get_template # +++ Added for PDF rendering
from xhtml2pdf import pisa # +++ Added for PDF generation
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Sum
from django.db.models.functions import TruncDate
from django.utils import timezone
from datetime import timedelta

# Import your models and serializers
from .models import Product, Order, Supplier
from .serializers import ProductSerializer, OrderSerializer, SupplierSerializer

# ==========================================
# 1. AUTHENTICATION VIEWS
# ==========================================

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard_ui')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard_ui')
        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'inventory/login.html')

def logout_view(request):
    logout(request)
    return redirect('login_ui')

# ==========================================
# 2. UI VIEWS (Protected Pages)
# ==========================================

@never_cache
@login_required
def dashboard_view(request):
    return render(request, 'inventory/dashboard.html')

@never_cache
@login_required
def inventory_view(request):
    return render(request, 'inventory/inventory.html')

@never_cache
@login_required
def reports_view(request):
    return render(request, 'inventory/report.html')

@never_cache
@login_required
def suppliers_view(request):
    return render(request, 'inventory/suppliers.html')

@never_cache
@login_required
def orders_view(request):
    return render(request, 'inventory/orders.html')

@never_cache
@login_required
def product_detail_view(request, id):
    return render(request, 'inventory/product_view.html', {'product_id': id})

# ==========================================
# 3. PDF INVOICE VIEW (New)
# ==========================================
@login_required
def invoice_pdf_view(request, order_id):
    try:
        order = Order.objects.get(pk=order_id)
    except Order.DoesNotExist:
        return HttpResponse("Order not found", status=404)

    # Context data for the invoice template
    context = {
        'order': order,
        'company_name': "MediLife Pharmacy",
        'company_address': "123 Health St, Wellness City, 400001",
        'date': timezone.now().date()
    }

    # Render HTML template
    template_path = 'inventory/invoice.html'
    template = get_template(template_path)
    html = template.render(context)

    # Create PDF response
    response = HttpResponse(content_type='application/pdf')
    # 'inline' opens in browser, 'attachment' downloads it
    response['Content-Disposition'] = f'inline; filename="invoice_{order_id}.pdf"'
    
    pisa_status = pisa.CreatePDF(html, dest=response)
    
    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response

# ==========================================
# 4. API VIEWS (Data for JS)
# ==========================================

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

@api_view(['GET'])
def product_detail_api(request, id):
    try:
        product = Product.objects.get(pk=id)
        serializer = ProductSerializer(product)
        return Response(serializer.data)
    except Product.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

@api_view(['GET', 'POST'])
def order_list(request):
    if request.method == 'GET':
        orders = Order.objects.all().order_by('-id')
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        serializer = OrderSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'POST'])
def supplier_list(request):
    if request.method == 'GET':
        suppliers = Supplier.objects.all()
        serializer = SupplierSerializer(suppliers, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        serializer = SupplierSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# ==========================================
# 5. DASHBOARD API
# ==========================================

@api_view(['GET'])
def dashboard_api(request):
    # 1. Time Period
    period = request.GET.get('period', 'weekly')
    days_back = 30 if period == 'monthly' else 7
    
    # 2. Inventory Stats
    total_products = Product.objects.count()
    total_stock = Product.objects.aggregate(Sum('stock_quantity'))['stock_quantity__sum'] or 0
    low_stock_count = Product.objects.filter(stock_quantity__lte=10).count()
    total_categories = Product.objects.values('category').distinct().count()
    
    # 3. Sales Financials
    total_revenue = Order.objects.aggregate(Sum('order_value'))['order_value__sum'] or 0
    total_sales_count = Order.objects.count()

    # 4. Graph Data
    today = timezone.now().date()
    start_date = today - timedelta(days=days_back - 1)
    
    sales_data = Order.objects.filter(expected_delivery__gte=start_date)\
        .annotate(date=TruncDate('expected_delivery'))\
        .values('date')\
        .annotate(total=Sum('order_value'))\
        .order_by('date')

    data_dict = {item['date']: item['total'] for item in sales_data}
    chart_labels = []
    chart_values = []
    
    current = start_date
    while current <= today:
        chart_labels.append(current.strftime("%b %d"))
        chart_values.append(data_dict.get(current, 0))
        current += timedelta(days=1)

    data = {
        "sales": {
            "revenue": total_revenue,
            "count": total_sales_count,
        },
        "inventory": {
            "total_products": total_products,
            "hand_quantity": total_stock,
            "low_stock": low_stock_count,
            "categories": total_categories
        },
        "graph": {
            "labels": chart_labels,
            "data": chart_values
        },
        "low_stock": [], 
        "top_selling": []
    }
    
    return Response(data)