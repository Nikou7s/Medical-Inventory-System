from django.urls import path
from . import views

urlpatterns = [
    # ... your existing patterns ...
    
    # Auth
    path('login/', views.login_view, name='login_ui'),
    path('logout/', views.logout_view, name='logout_ui'),

    # Pages
    path('', views.dashboard_view, name='dashboard_ui'),
    path('inventory/', views.inventory_view, name='inventory_ui'),
    path('product/<int:id>/', views.product_detail_view, name='product_detail_ui'),
    path('reports/', views.reports_view, name='reports_ui'),
    path('suppliers/', views.suppliers_view, name='suppliers_ui'),
    path('orders/', views.orders_view, name='orders_ui'),

    # --- NEW: PDF Invoice URL ---
    path('invoice/<int:order_id>/', views.invoice_pdf_view, name='invoice_pdf'),

    # APIs
    path('api/products/', views.product_list),
    path('api/products/<int:id>/', views.product_detail_api),
    path('api/orders/', views.order_list),
    path('api/suppliers/', views.supplier_list),
    path('api/dashboard/', views.dashboard_api),
]