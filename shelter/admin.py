from django.contrib import admin
from django.utils.html import format_html

from .models import AdoptionRequest, Animal, News, Species, VolunteerRequest
from .services import approve_request, reject_request


@admin.register(Species)
class SpeciesAdmin(admin.ModelAdmin):
    search_fields = ('name',)


@admin.register(Animal)
class AnimalAdmin(admin.ModelAdmin):
    list_display = ('thumb', 'name', 'species', 'sex', 'age_months',
                    'is_vaccinated', 'is_sterilized', 'status', 'arrived_at')
    list_display_links = ('thumb', 'name')
    list_filter = ('status', 'species', 'sex', 'is_vaccinated', 'is_sterilized')
    search_fields = ('name', 'breed')
    list_editable = ('status',)

    class Media:
        js = ('js/admin_preview.js',)

    @admin.display(description='Фото')
    def thumb(self, obj):
        if obj.photo:
            return format_html('<img src="{}" style="height:40px;border-radius:4px">', obj.photo.url)
        return '—'


@admin.register(AdoptionRequest)
class AdoptionRequestAdmin(admin.ModelAdmin):
    list_display = ('animal', 'user', 'phone', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('animal__name', 'user__username', 'phone')
    readonly_fields = ('created_at',)
    actions = ['approve', 'reject']

    @admin.action(description='Схвалити вибрані заявки')
    def approve(self, request, queryset):
        n = 0
        for r in queryset.filter(status=AdoptionRequest.Status.NEW):
            approve_request(r)
            n += 1
        self.message_user(request, f'Схвалено заявок: {n}')

    @admin.action(description='Відхилити вибрані заявки')
    def reject(self, request, queryset):
        n = 0
        for r in queryset.filter(status=AdoptionRequest.Status.NEW):
            reject_request(r)
            n += 1
        self.message_user(request, f'Відхилено заявок: {n}')


@admin.register(VolunteerRequest)
class VolunteerRequestAdmin(admin.ModelAdmin):
    list_display = ('user', 'direction', 'phone', 'status', 'created_at')
    list_filter = ('status', 'direction')
    search_fields = ('user__username', 'phone')
    actions = ['accept', 'decline']

    @admin.action(description='Прийняти вибрані заявки')
    def accept(self, request, queryset):
        queryset.update(status=VolunteerRequest.Status.ACCEPTED)

    @admin.action(description='Відхилити вибрані заявки')
    def decline(self, request, queryset):
        queryset.update(status=VolunteerRequest.Status.DECLINED)


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'published_at')
    search_fields = ('title', 'text')
    readonly_fields = ('author',)

    def save_model(self, request, obj, form, change):
        if not change:
            obj.author = request.user
        super().save_model(request, obj, form, change)
