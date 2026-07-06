from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from .models import Todo


class TodoAppTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='test@example.com', email='test@example.com', password='testpass123')

    def test_signup_creates_user(self):
        response = self.client.post(
            reverse('signup'),
            {
                'email': 'newuser@example.com',
                'password': 'testpass123',
                'password2': 'testpass123',
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(email='newuser@example.com').exists())

    def test_login_works(self):
        response = self.client.post(
            reverse('login'),
            {'email': 'test@example.com', 'password': 'testpass123'},
        )
        self.assertEqual(response.status_code, 302)

    def test_home_redirects_if_not_logged_in(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith('/login'))

    def test_can_create_todo_when_logged_in(self):
        self.client.login(username='test@example.com', password='testpass123')
        response = self.client.post(
            reverse('home'),
            {
                'title': 'Test Project',
                'description': 'Test Description',
                'status': 'todo',
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Todo.objects.filter(title='Test Project', user=self.user).exists())
