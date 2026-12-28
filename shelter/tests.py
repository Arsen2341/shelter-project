from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import AdoptionRequest, Animal, Species
from .services import approve_request


class ShelterTests(TestCase):
    def setUp(self):
        self.species = Species.objects.create(name='Кіт')
        self.animal = Animal.objects.create(
            name='Мурзик', species=self.species, sex='M', age_months=18,
            description='Лагідний кіт', arrived_at=date(2026, 1, 10))
        self.user = User.objects.create_user('olena', password='pass12345')
        self.other = User.objects.create_user('ivan', password='pass12345')
        self.url = reverse('adoption_create', args=[self.animal.pk])
        self.data = {'phone': '+380501234567', 'message': 'Маю досвід і умови для утримання'}

    def test_guest_redirected_to_login(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse('login'), resp['Location'])

    def test_create_adoption_request(self):
        self.client.login(username='olena', password='pass12345')
        resp = self.client.post(self.url, self.data)
        self.assertRedirects(resp, reverse('my_requests'))
        req = AdoptionRequest.objects.get()
        self.assertEqual(req.status, AdoptionRequest.Status.NEW)
        self.assertEqual(req.user, self.user)

    def test_invalid_phone_rejected(self):
        self.client.login(username='olena', password='pass12345')
        resp = self.client.post(self.url, {'phone': 'abc', 'message': 'текст'})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(AdoptionRequest.objects.count(), 0)

    def test_duplicate_active_request_blocked(self):
        self.client.login(username='olena', password='pass12345')
        self.client.post(self.url, self.data)
        self.client.post(self.url, self.data)
        self.assertEqual(AdoptionRequest.objects.count(), 1)

    def test_approve_updates_animal_status(self):
        req = AdoptionRequest.objects.create(animal=self.animal, user=self.user,
                                             phone='+380501234567', message='ok')
        approve_request(req, 'Чекаємо вас у притулку')
        self.animal.refresh_from_db()
        req.refresh_from_db()
        self.assertEqual(self.animal.status, Animal.Status.ADOPTED)
        self.assertEqual(req.status, AdoptionRequest.Status.APPROVED)

    def test_approve_rejects_other_requests(self):
        r1 = AdoptionRequest.objects.create(animal=self.animal, user=self.user,
                                            phone='+380501234567', message='ok')
        r2 = AdoptionRequest.objects.create(animal=self.animal, user=self.other,
                                            phone='+380671234567', message='ok')
        approve_request(r1)
        r2.refresh_from_db()
        self.assertEqual(r2.status, AdoptionRequest.Status.REJECTED)

    def test_adopted_animal_hidden_in_catalog(self):
        self.assertContains(self.client.get(reverse('animal_list')), 'Мурзик')
        self.animal.status = Animal.Status.ADOPTED
        self.animal.save()
        self.assertNotContains(self.client.get(reverse('animal_list')), 'Мурзик')

    def test_catalog_filter_by_species(self):
        dog = Species.objects.create(name='Собака')
        Animal.objects.create(name='Бімка', species=dog, sex='F', age_months=30,
                              description='x', arrived_at=date(2026, 2, 1))
        resp = self.client.get(reverse('animal_list'), {'species': dog.pk})
        self.assertContains(resp, 'Бімка')
        self.assertNotContains(resp, 'Мурзик')

    def test_reports_require_staff(self):
        self.client.login(username='olena', password='pass12345')
        resp = self.client.get(reverse('report_animals'))
        self.assertEqual(resp.status_code, 302)  # перенаправлення на вхід в адмінці
        User.objects.create_superuser('boss', 'b@e.com', 'pass12345')
        self.client.login(username='boss', password='pass12345')
        self.assertEqual(self.client.get(reverse('report_animals')).status_code, 200)
        self.assertEqual(self.client.get(reverse('report_requests')).status_code, 200)

    def test_admin_requires_staff(self):
        self.client.login(username='olena', password='pass12345')
        self.assertEqual(self.client.get('/admin/').status_code, 302)
