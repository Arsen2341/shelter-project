from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.db.models import Q

phone_validator = RegexValidator(
    r'^\+?\d{10,13}$',
    'Введіть телефон у форматі +380501234567 (10–13 цифр).',
)


def validate_image_size(f):
    if f.size > 5 * 1024 * 1024:
        raise ValidationError('Розмір фотографії не повинен перевищувати 5 МБ.')


class Species(models.Model):
    name = models.CharField('Вид', max_length=50, unique=True)

    class Meta:
        verbose_name = 'вид'
        verbose_name_plural = 'види'
        ordering = ['name']

    def __str__(self):
        return self.name


class Animal(models.Model):
    class Sex(models.TextChoices):
        MALE = 'M', 'Самець'
        FEMALE = 'F', 'Самка'

    class Status(models.TextChoices):
        AVAILABLE = 'available', 'Доступний'
        TREATMENT = 'treatment', 'На лікуванні'
        ADOPTED = 'adopted', 'Усиновлений'

    name = models.CharField('Кличка', max_length=80)
    species = models.ForeignKey(Species, on_delete=models.PROTECT, verbose_name='Вид')
    breed = models.CharField('Порода', max_length=80, blank=True)
    sex = models.CharField('Стать', max_length=1, choices=Sex.choices)
    age_months = models.PositiveSmallIntegerField('Вік (міс.)')
    description = models.TextField('Опис')
    photo = models.ImageField('Фото', upload_to='animals/', blank=True,
                              validators=[validate_image_size])
    is_vaccinated = models.BooleanField('Вакцинований', default=False)
    is_sterilized = models.BooleanField('Стерилізований', default=False)
    status = models.CharField('Статус', max_length=20, choices=Status.choices,
                              default=Status.AVAILABLE)
    arrived_at = models.DateField('Дата надходження')

    class Meta:
        verbose_name = 'тварина'
        verbose_name_plural = 'тварини'
        ordering = ['-arrived_at', 'name']

    def __str__(self):
        return f'{self.name} ({self.species})'

    @property
    def age_display(self):
        years, months = divmod(self.age_months, 12)
        parts = []
        if years:
            parts.append(f'{years} р.')
        if months or not years:
            parts.append(f'{months} міс.')
        return ' '.join(parts)


class AdoptionRequest(models.Model):
    class Status(models.TextChoices):
        NEW = 'new', 'Нова'
        APPROVED = 'approved', 'Схвалена'
        REJECTED = 'rejected', 'Відхилена'

    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name='requests',
                               verbose_name='Тварина')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             verbose_name='Заявник')
    phone = models.CharField('Телефон', max_length=20, validators=[phone_validator])
    message = models.TextField('Повідомлення')
    status = models.CharField('Статус', max_length=20, choices=Status.choices,
                              default=Status.NEW)
    admin_comment = models.TextField('Коментар адміністратора', blank=True)
    created_at = models.DateTimeField('Подано', auto_now_add=True)

    class Meta:
        verbose_name = 'заявка на усиновлення'
        verbose_name_plural = 'заявки на усиновлення'
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['animal', 'user'],
                condition=Q(status='new'),
                name='unique_active_request',
            )
        ]

    def __str__(self):
        return f'{self.user} → {self.animal.name} ({self.get_status_display()})'


class VolunteerRequest(models.Model):
    class Direction(models.TextChoices):
        WALKING = 'walking', 'Вигул'
        CARE = 'care', 'Догляд'
        TRANSPORT = 'transport', 'Транспортування'
        MEDIA = 'media', 'Фото та соцмережі'
        OTHER = 'other', 'Інше'

    class Status(models.TextChoices):
        NEW = 'new', 'Нова'
        ACCEPTED = 'accepted', 'Прийнята'
        DECLINED = 'declined', 'Відхилена'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             verbose_name='Заявник')
    phone = models.CharField('Телефон', max_length=20, validators=[phone_validator])
    direction = models.CharField('Напрям', max_length=20, choices=Direction.choices)
    comment = models.TextField('Коментар', blank=True)
    status = models.CharField('Статус', max_length=20, choices=Status.choices,
                              default=Status.NEW)
    created_at = models.DateTimeField('Подано', auto_now_add=True)

    class Meta:
        verbose_name = 'заявка волонтера'
        verbose_name_plural = 'заявки волонтерів'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user} — {self.get_direction_display()}'


class News(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                               on_delete=models.SET_NULL, verbose_name='Автор')
    title = models.CharField('Заголовок', max_length=200)
    text = models.TextField('Текст')
    published_at = models.DateTimeField('Опубліковано', auto_now_add=True)

    class Meta:
        verbose_name = 'новина'
        verbose_name_plural = 'новини'
        ordering = ['-published_at']

    def __str__(self):
        return self.title
