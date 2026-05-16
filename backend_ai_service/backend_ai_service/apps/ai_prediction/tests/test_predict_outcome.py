import datetime

from django.test import TestCase
from django.urls import reverse
from rest_framework import status

from apps.ai_prediction.models import *


class PredictOutcomeViewTest(TestCase):
    
    def setUp(self):
        # Set up any necessary initial data for the tests
        self.url =  reverse('prediction_scores')

        self.outcomes = [

            {
                'user_id':1, 'outcome':0.5, 'resolution':'hourly', 'datetime':datetime.datetime(2024,10,1,10,15)
            },
            {
                'user_id':1, 'outcome':0.2, 'resolution':'hourly', 'datetime':datetime.datetime(2024,10,1,11,15)
            },
            {
                'user_id':2, 'outcome':0.52, 'resolution':'hourly', 'datetime':datetime.datetime(2024,10,1,12,15)
            },
            {
                'user_id':2, 'outcome':0.33, 'resolution':'hourly', 'datetime':datetime.datetime(2024,10,2,13,15)
            },
            {
                'user_id':3, 'outcome':0.05, 'resolution':'hourly', 'datetime':datetime.datetime(2024,10,3,14,15)
            },
            {
                'user_id':3, 'outcome':0.5, 'resolution':'hourly', 'datetime':datetime.datetime(2024,10,3,10,15)
            },
            {
                'user_id':4, 'outcome':0.2, 'resolution':'daily', 'datetime':datetime.datetime(2024,10,3,11,15)
            },
            {
                'user_id':4, 'outcome':0.52, 'resolution':'daily', 'datetime':datetime.datetime(2024,10,3,12,15)
            },
            {
                'user_id':5, 'outcome':0.33, 'resolution':'daily', 'datetime':datetime.datetime(2024,10,3,13,15)
            },
            {
                'user_id':5, 'outcome':0.05, 'resolution':'daily', 'datetime':datetime.datetime(2024,10,4,14,15)
            },
        ]

        for item in self.outcomes:
            PredictionOutcome.objects.create(**item)

        self.valid_data = {
            'user_ids[]': '1',
            'start_datetime': '2024-10-01T10:30:45',
            'end_datetime': '2024-10-01T11:30:30',
            'resolution': 'hourly',
            'utc_offset': '05:00'
        }

        self.invalid_data = {
            'user_ids[]': '1,2,3',
            'start_datetime': 'invalid-date',  # Invalid date format
            'end_datetime': '2023-01-31',
            'resolution': 'daily',
            'utc_offset': '05:00'

        }

    def test_predict_outcome_success(self):
        """Test that the API returns a 200 status code for valid input."""
        response = self.client.get(self.url, self.valid_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('data', response.json())  # Check if 'data' exists in response
    
    def test_predict_outcome_invalid_date(self):
        """Test that the API returns a 400 status code for invalid input."""
        response = self.client.get(self.url, self.invalid_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('detail', response.json())  # Check if error message is included

    def test_missing_parameter(self):
        """Test that API returns 400 if a required parameter is missing."""
        incomplete_data = self.valid_data.copy()
        del incomplete_data['end_datetime']
        response = self.client.get(self.url, incomplete_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

