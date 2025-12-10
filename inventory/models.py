from django.db import models

class Category(models.Model):
    # We keep this model in case you want to use it later, 
    # but for now, we will store category as text in Product to make it easier.
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=100)
    
    # CHANGED: Changed to CharField so it accepts "Medicine" from your HTML dropdown
    category = models.CharField(max_length=50, null=True, blank=True) 
    
    # CHANGED: Renamed 'buying_price' to 'price' to match your JS and Serializer
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    # CHANGED: Renamed 'quantity' to 'stock_quantity' to match your JS and Serializer
    stock_quantity = models.IntegerField()
    
    threshold_value = models.IntegerField(default=10)
    expiry_date = models.DateField(null=True, blank=True)

    STATUS_CHOICES = [
        ("in", "In stock"),
        ("out", "Out of stock"),
        ("low", "Low stock"),
    ]

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="in")

    def __str__(self):
        return self.name

# inventory/models.py

class Order(models.Model):
    product_name = models.CharField(max_length=100)
    product_id = models.CharField(max_length=50, blank=True)
    category = models.CharField(max_length=50)
    order_value = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField()
    unit = models.CharField(max_length=20, blank=True) # e.g. Packets
    buying_price = models.DecimalField(max_digits=10, decimal_places=2)
    expected_delivery = models.DateField(null=True, blank=True)
    
    # Status choices for the table colors
    STATUS_CHOICES = [
        ('Delayed', 'Delayed'),
        ('Confirmed', 'Confirmed'),
        ('Returned', 'Returned'),
        ('Out for delivery', 'Out for delivery'),
    ]
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Confirmed')

    def __str__(self):
        return f"{self.product_name} - {self.status}"





class Supplier(models.Model):
    name = models.CharField(max_length=100)
    product = models.CharField(max_length=100) # e.g. Kit Kat
    category = models.CharField(max_length=50, blank=True)
    buying_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    contact_number = models.CharField(max_length=15)
    email = models.EmailField(blank=True)
    
    # "Taking Return" or "Not Taking Return"
    is_taking_return = models.BooleanField(default=True) 

    def __str__(self):
        return self.name