from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateparse import parse_date

from .forms import (AdoptionRequestForm, AnimalFilterForm, RegisterForm,
                    VolunteerRequestForm)
from .models import AdoptionRequest, Animal, News

PAGE_SIZE = 9  # k у формулі (2.1)


def home(request):
    animals = (Animal.objects.select_related('species')
               .filter(status=Animal.Status.AVAILABLE)[:3])
    news = News.objects.all()[:3]
    return render(request, 'shelter/home.html', {'animals': animals, 'news': news})


def animal_list(request):
    qs = Animal.objects.select_related('species').filter(status=Animal.Status.AVAILABLE)
    form = AnimalFilterForm(request.GET)
    if form.is_valid():
        d = form.cleaned_data
        if d['species']:
            qs = qs.filter(species=d['species'])
        if d['sex']:
            qs = qs.filter(sex=d['sex'])
        if d['max_age'] is not None:
            qs = qs.filter(age_months__lte=d['max_age'])
        if d['q']:
            qs = qs.filter(Q(name__icontains=d['q']) | Q(breed__icontains=d['q']))
    page = Paginator(qs, PAGE_SIZE).get_page(request.GET.get('page'))
    params = request.GET.copy()
    params.pop('page', None)
    return render(request, 'shelter/animal_list.html', {
        'page': page, 'form': form, 'querystring': params.urlencode(),
    })


def animal_detail(request, pk):
    animal = get_object_or_404(Animal.objects.select_related('species'), pk=pk)
    has_active = (request.user.is_authenticated and AdoptionRequest.objects.filter(
        animal=animal, user=request.user, status=AdoptionRequest.Status.NEW).exists())
    return render(request, 'shelter/animal_detail.html',
                  {'animal': animal, 'has_active': has_active})


@login_required
def adoption_create(request, pk):
    animal = get_object_or_404(Animal, pk=pk, status=Animal.Status.AVAILABLE)
    if AdoptionRequest.objects.filter(animal=animal, user=request.user,
                                      status=AdoptionRequest.Status.NEW).exists():
        messages.warning(request, 'У вас вже є активна заявка на цю тварину.')
        return redirect('animal_detail', pk=pk)
    form = AdoptionRequestForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        obj = form.save(commit=False)
        obj.animal, obj.user = animal, request.user
        obj.save()
        messages.success(request, 'Заявку надіслано. Очікуйте рішення адміністратора.')
        return redirect('my_requests')
    return render(request, 'shelter/adoption_form.html', {'form': form, 'animal': animal})


@login_required
def my_requests(request):
    reqs = AdoptionRequest.objects.filter(user=request.user).select_related('animal')
    vols = request.user.volunteerrequest_set.all()
    return render(request, 'shelter/my_requests.html', {'requests_list': reqs, 'volunteer_list': vols})


@login_required
def volunteer_create(request):
    form = VolunteerRequestForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        obj = form.save(commit=False)
        obj.user = request.user
        obj.save()
        messages.success(request, 'Дякуємо! Заявку волонтера надіслано.')
        return redirect('my_requests')
    return render(request, 'shelter/volunteer_form.html', {'form': form})


def news_list(request):
    page = Paginator(News.objects.all(), 6).get_page(request.GET.get('page'))
    return render(request, 'shelter/news_list.html', {'page': page})


def news_detail(request, pk):
    return render(request, 'shelter/news_detail.html', {'item': get_object_or_404(News, pk=pk)})


def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Реєстрацію завершено. Ласкаво просимо!')
        return redirect('home')
    return render(request, 'registration/register.html', {'form': form})


@staff_member_required
def report_animals(request):
    animals = Animal.objects.select_related('species').order_by('species__name', 'name')
    return render(request, 'shelter/report_animals.html', {'animals': animals})


@staff_member_required
def report_requests(request):
    qs = AdoptionRequest.objects.select_related('animal', 'user')
    date_from = parse_date(request.GET.get('from', '') or '')
    date_to = parse_date(request.GET.get('to', '') or '')
    if date_from:
        qs = qs.filter(created_at__date__gte=date_from)
    if date_to:
        qs = qs.filter(created_at__date__lte=date_to)
    return render(request, 'shelter/report_requests.html', {
        'items': qs, 'date_from': date_from, 'date_to': date_to,
    })
