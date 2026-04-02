import os
import django

# Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mmorpg_portal.settings')
django.setup()

from myapp.models import Advertisement

# Выполняем запрос
ads = Advertisement.objects.all()

if ads:
    print("ID | Title | Author ID")
    print("-" * 30)
    for ad in ads:
        print(f"{ad.id} | {ad.title} | {ad.author_id}")
else:
    print("No advertisements found")