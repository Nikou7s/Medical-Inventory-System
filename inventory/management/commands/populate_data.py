import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from inventory.models import Product, Supplier, Order

class Command(BaseCommand):
    help = 'Wipe database and repopulate with 2 months of realistic data'

    def handle(self, *args, **kwargs):
        self.stdout.write("⚠️  Wiping all existing data...")
        Order.objects.all().delete()
        Product.objects.all().delete()
        Supplier.objects.all().delete()

        self.stdout.write("Creating Suppliers...")
        supplier_data = [
            {"name": "Pfizer Dist.", "prod": "Antibiotics", "cat": "Medicine", "email": "contact@pfizer.com"},
            {"name": "Johnson & Johnson", "prod": "Bandages", "cat": "Supplies", "email": "sales@jnj.com"},
            {"name": "MedEquip Inc", "prod": "Stethoscopes", "cat": "Equipment", "email": "info@medequip.com"},
            {"name": "Sun Pharma", "prod": "Painkillers", "cat": "Medicine", "email": "orders@sunpharma.com"},
            {"name": "3M Health", "prod": "Masks", "cat": "Supplies", "email": "support@3m.com"},
            {"name": "Cipla Ltd", "prod": "Inhalers", "cat": "Medicine", "email": "orders@cipla.com"},
            {"name": "Bayer Crop", "prod": "Supplements", "cat": "Supplements", "email": "support@bayer.com"},
        ]

        for s in supplier_data:
            Supplier.objects.create(
                name=s["name"],
                product=s["prod"],
                category=s["cat"],
                buying_price=random.randint(100, 5000),
                contact_number=f"98765{random.randint(10000, 99999)}",
                email=s["email"],
                is_taking_return=random.choice([True, False])
            )

        self.stdout.write("Creating Products with Stock Variety...")
        products_list = [
            {"name": "Paracetamol 500mg", "cat": "Medicine", "price": 20},
            {"name": "Amoxicillin 250mg", "cat": "Medicine", "price": 85},
            {"name": "Digital Thermometer", "cat": "Equipment", "price": 450},
            {"name": "N95 Face Mask", "cat": "Supplies", "price": 150},
            {"name": "Stethoscope", "cat": "Equipment", "price": 1200},
            {"name": "Vitamin C Tablets", "cat": "Supplements", "price": 120},
            {"name": "Bandage Roll", "cat": "Supplies", "price": 40},
            {"name": "Insulin Syringe", "cat": "Equipment", "price": 25},
            {"name": "Cough Syrup", "cat": "Medicine", "price": 110},
            {"name": "BP Monitor", "cat": "Equipment", "price": 2500},
            {"name": "Hand Sanitizer", "cat": "Supplies", "price": 90},
            {"name": "Surgical Gloves", "cat": "Supplies", "price": 300},
            {"name": "Calcium Sandoz", "cat": "Supplements", "price": 210},
            {"name": "Inhaler", "cat": "Medicine", "price": 350},
            {"name": "Glucometer", "cat": "Equipment", "price": 1100},
        ]

        db_products = []
        threshold = 10

        for i, p in enumerate(products_list):
            # Force variety in stock levels
            # First 2 items = Out of Stock
            if i < 2:
                qty = 0
            # Next 3 items = Low Stock (1-9)
            elif i < 5:
                qty = random.randint(1, 9)
            # Rest = Healthy Stock (20-150)
            else:
                qty = random.randint(20, 150)
            
            # Determine status based on quantity
            if qty == 0:
                status = 'out'
            elif qty <= threshold:
                status = 'low'
            else:
                status = 'in'

            prod = Product.objects.create(
                name=p["name"],
                category=p["cat"],
                price=p["price"],
                stock_quantity=qty,
                threshold_value=threshold,
                expiry_date=timezone.now().date() + timedelta(days=random.randint(30, 365)),
                status=status
            )
            db_products.append(prod)

        self.stdout.write("Creating 2 Months of Order History...")
        statuses = ['Confirmed', 'Delayed', 'Out for delivery', 'Returned']
        
        # Create 150 orders to populate the graph nicely
        for _ in range(150): 
            prod = random.choice(db_products)
            # Random quantity 1-20
            qty = random.randint(1, 20)
            
            # Random date within LAST 60 DAYS (2 Months)
            days_ago = random.randint(0, 60)
            order_date = timezone.now() - timedelta(days=days_ago)
            
            Order.objects.create(
                product_name=prod.name,
                product_id=f"PID-{prod.id}",
                category=prod.category,
                quantity=qty,
                unit="Packets" if prod.category == "Medicine" else "Units",
                buying_price=prod.price,
                # Order Value = Price * Qty
                order_value=prod.price * qty,
                # Delivery date is usually order date + 1-3 days
                expected_delivery=order_date.date() + timedelta(days=random.randint(1, 3)),
                status=random.choice(statuses)
            )

        self.stdout.write(self.style.SUCCESS('✅ Success! Database populated with 2 months of diverse data.'))