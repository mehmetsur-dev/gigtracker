from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from .models import Client, Gig
from decimal import Decimal


class BaseTestCase(TestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(username='usera', password='testpass123')
        self.user_b = User.objects.create_user(username='userb', password='testpass123')

        self.client_a = Client.objects.create(user=self.user_a, name='Client A')
        self.client_b = Client.objects.create(user=self.user_b, name='Client B')

        self.gig_a = Gig.objects.create(
            user=self.user_a, client=self.client_a, title='Gig A', price=100
        )
        self.gig_b = Gig.objects.create(
            user=self.user_b, client=self.client_b, title='Gig B', price=200
        )


class LoginRequiredTests(BaseTestCase):
    def test_list_redirects_when_logged_out(self):
        response = self.client.get(reverse('gig-list'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('login', response.url)

    def test_create_redirects_when_logged_out(self):
        response = self.client.get(reverse('gig-create'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('login', response.url)


class IsolationTests(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.client.login(username='userb', password='testpass123')

    def test_other_user_gets_404_on_detail(self):
        response = self.client.get(reverse('gig-detail', kwargs={'pk': self.gig_a.pk}))
        self.assertEqual(response.status_code, 404)

    def test_other_user_gets_404_on_update(self):
        response = self.client.get(reverse('gig-update', kwargs={'pk': self.gig_a.pk}))
        self.assertEqual(response.status_code, 404)

    def test_other_user_gets_404_on_delete(self):
        response = self.client.post(reverse('gig-delete', kwargs={'pk': self.gig_a.pk}))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Gig.objects.filter(pk=self.gig_a.pk).exists())

    def test_list_shows_only_own_gigs(self):
        response = self.client.get(reverse('gig-list'))
        self.assertContains(response, 'Gig B')
        self.assertNotContains(response, 'Gig A')


class OwnerAccessTests(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.client.login(username='usera', password='testpass123')

    def test_owner_can_see_detail(self):
        response = self.client.get(reverse('gig-detail', kwargs={'pk': self.gig_a.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Gig A')

    def test_owner_can_delete(self):
        self.client.post(reverse('gig-delete', kwargs={'pk': self.gig_a.pk}))
        self.assertFalse(Gig.objects.filter(pk=self.gig_a.pk).exists())


class CreateTests(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.client.login(username='usera', password='testpass123')

    def test_create_gig_sets_logged_in_user(self):
        response = self.client.post(reverse('gig-create'), {
            'client': self.client_a.pk,
            'title': 'New Gig',
            'description': '',
            'price': '50.00',
            'status': 'pending',
        })
        self.assertEqual(response.status_code, 302)
        gig = Gig.objects.get(title='New Gig')
        self.assertEqual(gig.user, self.user_a)

    def test_cannot_use_another_users_client(self):
        response = self.client.post(reverse('gig-create'), {
            'client': self.client_b.pk,
            'title': 'Sneaky Gig',
            'price': '50.00',
            'status': 'pending',
        })
        self.assertEqual(response.status_code, 200) 
        self.assertFalse(Gig.objects.filter(title='Sneaky Gig').exists())

    def test_create_client_sets_logged_in_user(self):
        response = self.client.post(reverse('client-create'), {
            'name': 'Fresh Client',
            'email': 'fresh@example.com',
        })
        self.assertEqual(response.status_code, 302)
        new_client = Client.objects.get(name='Fresh Client')
        self.assertEqual(new_client.user, self.user_a)


class PaginationTests(BaseTestCase):
    def setUp(self):
        super().setUp()
        for i in range(5):
            Gig.objects.create(
                user=self.user_a, client=self.client_a, title=f'Extra {i}', price=10
            )
        self.client.login(username='usera', password='testpass123')

    def test_first_page_has_five_gigs(self):
        response = self.client.get(reverse('gig-list'))
        self.assertEqual(len(response.context['page_obj']), 5)

    def test_second_page_has_one_gig(self):
        response = self.client.get(reverse('gig-list') + '?page=2')
        self.assertEqual(len(response.context['page_obj']), 1)


class SearchFilterTotalsTests(BaseTestCase):
    def setUp(self):
        super().setUp()
        Gig.objects.create(
            user=self.user_a, client=self.client_a, title='Logo Design',
            price=50, status='delivered', is_paid=True,
        )
        Gig.objects.create(
            user=self.user_a, client=self.client_a, title='Website Build',
            price=300, status='in_progress', is_paid=False,
        )
        self.client.login(username='usera', password='testpass123')

    def get_titles(self, url):
        response = self.client.get(url)
        return {gig.title for gig in response.context['gigs']}

    def test_search_finds_matching_title(self):
        titles = self.get_titles(reverse('gig-list') + '?q=logo')
        self.assertEqual(titles, {'Logo Design'})

    def test_search_is_case_insensitive(self):
        titles = self.get_titles(reverse('gig-list') + '?q=LOGO')
        self.assertEqual(titles, {'Logo Design'})

    def test_status_filter(self):
        titles = self.get_titles(reverse('gig-list') + '?status=delivered')
        self.assertEqual(titles, {'Logo Design'})

    def test_search_and_status_combined(self):
        titles = self.get_titles(reverse('gig-list') + '?q=logo&status=pending')
        self.assertEqual(titles, set())

    def test_dashboard_totals(self):
        response = self.client.get(reverse('gig-list'))
        self.assertEqual(response.context['total_paid'], Decimal('50.00'))
        self.assertEqual(response.context['total_unpaid'], Decimal('400.00'))

    def test_totals_ignore_other_users_gigs(self):
        response = self.client.get(reverse('gig-list'))
        self.assertNotEqual(response.context['total_unpaid'], Decimal('600.00'))