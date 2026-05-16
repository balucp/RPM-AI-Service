import datetime
# import requests

from django.test import TestCase
from django.urls import reverse
from rest_framework import status


class AddUserVitalSignView(TestCase):

    def setUp(self):

        self.url =  reverse('save_vitals_data')
        self.valid_data = {
            "user_id": 17,
            "datetime": "2024-10-04 11:12:23",
            "data": {
                "rr": 2,
                "hr": 3,
                "spo2": None,
                "body_temp": 44.3
            }
        }

        self.invalid_data = {
            "user_id": 15,
            "datetime": "invalid",
            "data": {
                "rr": 'abv',
                "hr": 3,
                "spo2": 4,
                "body_temp": 44.3
            }
        }

    def test_add_vitalsign_success(self):
        """Test that the API returns a 200 status code for valid input."""
        response = self.client.post(self.url, data=self.valid_data, content_type='application/json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('data', response.json())  # Check if 'data' exists in response

    def test_add_vitalsign_invalid_data(self):
        """Test that the API returns a 400 status code for invalid input."""
        response = self.client.post(self.url, data=self.invalid_data, content_type='application/json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('detail', response.json())  # Check if error message is included

    def test_add_vitalsign_missing_parameter(self):
        """Test that API returns 400 if a required parameter is missing."""
        incomplete_data = self.valid_data.copy()
        del incomplete_data['datetime']
        response = self.client.post(self.url, data=incomplete_data, content_type='application/json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

