import json
from io import BytesIO
from urllib.request import Request, urlopen

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image

from shelter.models import Animal

CAT = 'https://cataas.com/cat'
DOG = 'https://dog.ceo/api/breeds/image/random'
CAT_TAGS = {'Сніжана': 'white', 'Рудий': 'orange'}
DOG_BREEDS = {'Вівчарка': 'german/shepherd', 'Лабрадор': 'labrador'}


def fetch(url):
    request = Request(url, headers={'User-Agent': 'shelter-demo'})
    with urlopen(request, timeout=20) as response:
        return response.read()


def download(animal):
    if animal.species.name == 'Кіт':
        tag = CAT_TAGS.get(animal.name)
        if tag:
            try:
                return fetch(f'{CAT}/{tag}')
            except OSError:
                pass  # немає фото з таким тегом: беремо будь-яке
        return fetch(CAT)
    if animal.species.name == 'Собака':
        breed = DOG_BREEDS.get(animal.breed)
        api = f'https://dog.ceo/api/breed/{breed}/images/random' if breed else DOG
        return fetch(json.loads(fetch(api))['message'])
    return None


class Command(BaseCommand):
    help = 'Завантажує демонстраційні фото тваринам, у яких їх немає'

    def handle(self, *args, **options):
        for animal in Animal.objects.select_related('species'):
            if animal.photo:
                continue
            try:
                data = download(animal)
                if data is None:
                    continue
                image = Image.open(BytesIO(data)).convert('RGB')
                image.thumbnail((900, 900))
                out = BytesIO()
                image.save(out, 'JPEG', quality=85)
                animal.photo.save(f'animal_{animal.pk}.jpg', ContentFile(out.getvalue()))
                self.stdout.write(self.style.SUCCESS(f'{animal.name}: фото додано'))
            except Exception as error:
                self.stderr.write(f'{animal.name}: не вдалося ({error})')
