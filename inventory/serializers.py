from rest_framework import serializers
from .models import Product

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        # List the fields you want to send to the frontend
        fields = ['id', 'name', 'category', 'stock_quantity', 'price', 'expiry_date']


from .models import Order # +++ Import Order

class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = '__all__'

from .models import Supplier # +++ Import Supplier

class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = '__all__'