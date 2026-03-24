from django.test import TestCase, Client
from .models import Url

class ShortenerTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_create_and_list_and_redirect(self):
        # create
        resp = self.client.post('/create', data='{"url": "https://example.com"}',
                                content_type='application/json')
        self.assertEqual(resp.status_code, 201)
        data = resp.json()
        slug = data['slug']
        self.assertIn('short_url', data)

        # list should include the created url
        list_resp = self.client.get('/list')
        self.assertEqual(list_resp.status_code, 200)
        list_data = list_resp.json()
        self.assertTrue(any(item['slug'] == slug for item in list_data))

        # redirect should work and increment hit_count
        redirect_resp = self.client.get(f'/{slug}')
        self.assertIn(redirect_resp.status_code, (302, 301))
        url_obj = Url.objects.get(uuid=slug)
        self.assertEqual(url_obj.hit_count, 1)
