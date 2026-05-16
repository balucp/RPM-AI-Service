import datetime
# import requests

from django.test import TestCase
from django.urls import reverse
from rest_framework import status


class RunPredictionView(TestCase):

    def setUp(self):

        self.url =  reverse('run_prediction')
        self.valid_data = {
            "resolution": "hourly",
            "configuration": "string",
            "demographics": [
                {
                  "user_id": 1,
                  "age": 20,
                  "gender": "MALE"
                }
              ]
        }


        self.invalid_data = {
            "resolution": True,
            "configuration": "strinllllllllllllg",
            "demographics": [
                {
                  "user_id": 'abc',
                  "age": 0,
                  "gender": "stringsdassd"
                }
              ]
        }




    def test_run_prediction_success(self):
        """Test that the API returns a 200 status code for valid input."""
        response = self.client.post(self.url, data=self.valid_data, content_type='application/json')
        # print(response.json())
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('data', response.json())  # Check if 'data' exists in response

    def test_run_prediction_invalid_data(self):
        """Test that the API returns a 400 status code for invalid input."""
        response = self.client.post(self.url, data=self.invalid_data, content_type='application/json')
        # print(response.json())
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('detail', response.json())  # Check if error message is included

    def test_run_prediction_missing_parameter(self):
        """Test that API returns 400 if a required parameter is missing."""
        incomplete_data = self.valid_data.copy()
        del incomplete_data['configuration']
        response = self.client.post(self.url, data=incomplete_data, content_type='application/json')
        print(response.json())
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

