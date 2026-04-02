import os
import django
from django.core.management.base import BaseCommand

# Настройка Django перед импортом моделей
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mmorpg_portal.settings')
django.setup()

from myapp.models import Advertisement


class Command(BaseCommand):
    help = 'Show all advertisements'

    def handle(self, *args, **options):
        ads = Advertisement.objects.all()
        if ads:
            for ad in ads:
                self.stdout.write(f'ID: {ad.id}, Title: {ad.title}, Author ID: {ad.author_id}')
        else:
            self.stdout.write('No advertisements found')