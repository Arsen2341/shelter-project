from datetime import date, timedelta

from django.core.management.base import BaseCommand

from shelter.models import Animal, News, Species


class Command(BaseCommand):
    help = 'Додає демонстраційні дані (види, тварини, новини)'

    def handle(self, *args, **options):
        cat, _ = Species.objects.get_or_create(name='Кіт')
        dog, _ = Species.objects.get_or_create(name='Собака')
        today = date.today()
        demo = [
            ('Мурзик', cat, 'Європейська короткошерста', 'M', 18, True, True, 'Лагідний і спокійний кіт, любить сидіти на руках.'),
            ('Сніжана', cat, '', 'F', 24, True, True, 'Граційна біла кішка, добре ладнає з дітьми.'),
            ('Рудий', cat, '', 'M', 8, False, False, 'Грайливе кошеня, обожнює м’ячики.'),
            ('Бімка', dog, 'Метис', 'F', 30, True, False, 'Активна й дружелюбна собака, потребує щоденних прогулянок.'),
            ('Барон', dog, 'Вівчарка', 'M', 48, True, True, 'Розумний і вірний пес, пройшов базове дресирування.'),
            ('Лайка', dog, '', 'F', 6, False, False, 'Цуценя, яке шукає турботливу родину.'),
            ('Пушок', cat, 'Персидська', 'M', 36, True, True, 'Спокійний пухнастий кіт, потребує догляду за шерстю.'),
            ('Рекс', dog, 'Лабрадор', 'M', 60, True, True, 'Добрий і слухняний, ідеальний компаньйон.'),
        ]
        created = 0
        for i, (name, sp, breed, sex, age, vac, ster, desc) in enumerate(demo):
            _, was_new = Animal.objects.get_or_create(
                name=name, species=sp,
                defaults=dict(breed=breed, sex=sex, age_months=age, is_vaccinated=vac,
                              is_sterilized=ster, description=desc,
                              arrived_at=today - timedelta(days=10 * (i + 1))))
            created += was_new
        if not News.objects.exists():
            News.objects.create(title='Відкрито новий сайт притулку',
                                text='Тепер переглядати тварин і подавати заявки на усиновлення можна онлайн.')
            News.objects.create(title='Потрібні волонтери на вихідні',
                                text='Шукаємо людей для вигулу собак та допомоги з доглядом. Подайте заявку на сайті.')
        self.stdout.write(self.style.SUCCESS(f'Додано тварин: {created}'))
