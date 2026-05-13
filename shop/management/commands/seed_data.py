from django.core.management.base import BaseCommand
from shop.models import Product, Category
import requests


class Command(BaseCommand):
    help = 'Seed products from DummyJSON API'

    def handle(self, *args, **options):
        API_URL = "https://dummyjson.com/products?limit=100"

        try:
            response = requests.get(API_URL, timeout=30)
            response.raise_for_status()
            data = response.json()

            products = data.get('products', [])

            if not products:
                self.stdout.write(self.style.ERROR('❌ No products found'))
                return

            imported_count = 0
            updated_count = 0

            for product in products:
                # ✅ Dynamic category (AUTO CREATE)
                category_name = product.get('category', 'uncategorized').lower()

                category_obj, _ = Category.objects.get_or_create(
                    name=category_name
                )

                # ✅ Image handling
                image_url = (
                    product.get('thumbnail')
                    or (product.get('images')[0] if product.get('images') else None)
                    or "https://via.placeholder.com/400x400?text=No+Image"
                )

                if image_url and image_url.startswith("http://"):
                    image_url = image_url.replace("http://", "https://")

                # ✅ Create or Update product
                product_obj, created = Product.objects.update_or_create(
                    api_id=product.get('id'),
                    defaults={
                        'title': product.get('title', 'No Title'),
                        'price': product.get('price', 0),
                        'description': product.get('description', ''),
                        'category': category_obj,
                        'image_url': image_url,
                    }
                )

                if created:
                    imported_count += 1
                else:
                    updated_count += 1

            self.stdout.write(
                self.style.SUCCESS(
                    f'🎉 Imported: {imported_count}, Updated: {updated_count}'
                )
            )

        except requests.exceptions.RequestException as e:
            self.stdout.write(self.style.ERROR(f'❌ API Error: {e}'))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Error: {e}'))