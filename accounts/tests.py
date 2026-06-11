from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

class LoginTests(TestCase):
    def setUp(self):
        self.username = 'testuser'
        self.password = 'testpassword'
        self.user = User.objects.create_user(username=self.username, password=self.password)

    def test_login_valid(self):
        response = self.client.post(reverse('login'), {
            'username': self.username,
            'password': self.password,
        })
        self.assertEqual(response.status_code, 302)  # Should redirect on successful login
        self.assertRedirects(response, reverse('chat:home'))

    def test_login_invalid(self):
        response = self.client.post(reverse('login'), {
            'username': 'wronguser',
            'password': 'wrongpassword',
        })
        self.assertEqual(response.status_code, 200)  
        self.assertContains(response, "Invalid username or password.")

    def test_login_empty_fields(self):
        response = self.client.post(reverse('login'), {
            'username': '',
            'password': '',
        })
        self.assertEqual(response.status_code, 200)  
        self.assertContains(response, "This field is required.")

if __name__ == '__main__':
    TestCase.main()
