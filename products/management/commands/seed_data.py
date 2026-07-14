"""
Management command to populate the database with sample data for demo/testing.
Usage: python manage.py seed_data
"""
import random
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta

from accounts.models import User
from products.models import Category, Brand, Product, ProductImage, Coupon


CATEGORIES = ["Electronics", "Fashion", "Shoes", "Mobiles", "Laptops", "Accessories", "Home Appliances"]
BRANDS = ["Aurora", "Nimbus", "Vertex", "Zenith", "Orbit", "Falcon"]

SAMPLE_PRODUCTS = {
    "Electronics": ["Wireless Headphones", "Bluetooth Speaker", "Smart Watch", "4K Television", "Gaming Console"],
    "Fashion": ["Cotton T-Shirt", "Denim Jacket", "Summer Dress", "Formal Shirt", "Winter Hoodie"],
    "Shoes": ["Running Shoes", "Leather Loafers", "Canvas Sneakers", "Hiking Boots", "Sports Sandals"],
    "Mobiles": ["Smartphone Pro", "Smartphone Lite", "Rugged Phone", "Foldable Phone", "Budget Phone"],
    "Laptops": ["Ultrabook 14", "Gaming Laptop", "2-in-1 Convertible", "Business Laptop", "Student Laptop"],
    "Accessories": ["Leather Wallet", "Sunglasses", "Backpack", "Wrist Watch", "Phone Case"],
    "Home Appliances": ["Air Fryer", "Microwave Oven", "Vacuum Cleaner", "Coffee Maker", "Electric Kettle"],
}


class Command(BaseCommand):
    help = "Seed the database with sample categories, brands, and products."

    def handle(self, *args, **options):
        # Superuser
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser(username="admin", email="admin@shopease.example.com", password="Admin@12345")
            self.stdout.write(self.style.SUCCESS("Created superuser 'admin' / password 'Admin@12345'"))

        categories = {}
        for name in CATEGORIES:
            cat, _ = Category.objects.get_or_create(name=name, defaults={"description": f"Shop the best {name.lower()}."})
            categories[name] = cat

        brands = []
        for name in BRANDS:
            brand, _ = Brand.objects.get_or_create(name=name)
            brands.append(brand)

        count = 0
        for cat_name, products in SAMPLE_PRODUCTS.items():
            for i, pname in enumerate(products):
                sku = f"{cat_name[:3].upper()}-{i+1:04d}"
                if Product.objects.filter(sku=sku).exists():
                    continue
                Product.objects.create(
                    name=pname,
                    sku=sku,
                    category=categories[cat_name],
                    brand=random.choice(brands),
                    description=f"{pname} — premium quality, built to last, backed by our satisfaction guarantee. "
                                 f"Perfect for everyday use with a sleek modern design.",
                    short_description=f"High quality {pname.lower()} at a great price.",
                    price=Decimal(random.randrange(499, 49999, 100)),
                    discount_percent=random.choice([0, 0, 10, 15, 20, 30]),
                    stock=random.randint(0, 50),
                    is_featured=random.random() < 0.3,
                    is_new_arrival=random.random() < 0.3,
                    is_best_seller=random.random() < 0.3,
                    sales_count=random.randint(0, 200),
                )
                count += 1

        Coupon.objects.get_or_create(
            code="WELCOME10",
            defaults={
                "discount_percent": 10, "active": True,
                "valid_from": timezone.now() - timedelta(days=1),
                "valid_to": timezone.now() + timedelta(days=365),
                "min_order_amount": 0,
            },
        )
        Coupon.objects.get_or_create(
            code="SAVE500",
            defaults={
                "discount_percent": 15, "active": True,
                "valid_from": timezone.now() - timedelta(days=1),
                "valid_to": timezone.now() + timedelta(days=365),
                "min_order_amount": 2000,
            },
        )

        self.stdout.write(self.style.SUCCESS(f"Seeded {count} new products across {len(categories)} categories."))
        self.stdout.write(self.style.SUCCESS("Coupons created: WELCOME10 (10% off), SAVE500 (15% off orders above ₹2000)"))
