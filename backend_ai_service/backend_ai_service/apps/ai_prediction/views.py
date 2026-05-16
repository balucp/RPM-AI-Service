import sys
import traceback
from collections import defaultdict
from datetime import timedelta, timezone

from django.shortcuts import render
from django.db import transaction
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from rest_framework.views import APIView
from rest_framework import generics, status
from rest_framework.response import Response

from apps.ai_prediction.models import *
from apps.ai_prediction.serializers import *
from apps.ai_prediction.tasks import *


# Create your views here.

class AddUserVitalSignView(APIView):

    """
    API view for adding user vital signs.

    This view handles the POST request to create a new vital sign entry for a user. 
    It expects the request body to contain the required fields as defined in 
    the AddVitalSignSerializer.

    Upon receiving a valid request, it will:
    1. Validate the input data using the serializer.
    2. Extract the relevant fields from the validated data.
    3. Create a new UserVitalSigns record in the database.

    Responses:
        - 200: Success response indicating that the vital signs have been added successfully.
        - 400: Invalid input response when the provided data does not meet the validation criteria.

    Attributes:
        swagger_auto_schema: Decorator to document the API endpoint using Swagger.
    """

    @swagger_auto_schema(
        request_body=AddVitalSignSerializer,
        responses={200: openapi.Response('Success'),
        400: 'Invalid input'}
    )
    def post(self, request):
        serializer = AddVitalSignSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            serializer_data = serializer.validated_data
            vital_data = serializer_data.get('data')
            vital_data['user_id'] = serializer_data.get('user_id')
            vital_data['datetime'] = serializer_data.get('datetime')
            with transaction.atomic():
                UserVitalSigns.objects.create(**vital_data)
                return Response(
                    {
                        "message": 'vital signs added successfully', 
                        "data": None
                    },
                    status=200
                )


class PredictOutcomeView(APIView):

    """
    API view for predicting outcomes based on user IDs and date range.

    This view handles GET requests to fetch prediction outcomes for specified users 
    within a given date range and resolution. It expects the following query parameters:

    - `user_ids[]`: A list of user IDs to retrieve predictions for.
    - `start_datetime`: The start date for the predictions in the format YYYY-MM-DDTHH:MM:SS.
    - `end_datetime`: The end date for the predictions in the format YYYY-MM-DDTHH:MM:SS.
    - `resolution`: The resolution of the predictions (hourly, daily).
    - `utc_offset`: The UTC time difference.

    Upon receiving a valid request, it will:
    1. Validate the input query parameters using the PredictionOutcomeQueryParamsSerializer.
    2. Fetch the relevant prediction outcomes from the database based on the provided criteria.
    3. Group the prediction outcomes by user ID and serialize the response data.

    Responses:
        - 200: A successful response containing the prediction outcomes for the specified users.
        - 400: An error response indicating that the provided query parameters are invalid.

    Attributes:
        swagger_auto_schema: Decorator to document the API endpoint using Swagger.
    """

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter(
                'user_ids[]', openapi.IN_QUERY, 
                description="List of user IDs", 
                type=openapi.TYPE_ARRAY, 
                items=openapi.Items(type=openapi.TYPE_INTEGER), 
                required=True
            ),
            openapi.Parameter(
                'start_datetime', openapi.IN_QUERY, 
                description="Start datetime (YYYY-MM-DDTHH:MM:SS)", 
                type=openapi.TYPE_STRING, 
                required=True
            ),
            openapi.Parameter(
                'end_datetime', openapi.IN_QUERY, 
                description="End datetime (YYYY-MM-DDTHH:MM:SS)", 
                type=openapi.TYPE_STRING, 
                required=True
            ),
            openapi.Parameter(
                'resolution', openapi.IN_QUERY, 
                description="Resolution (hourly, daily)", 
                type=openapi.TYPE_STRING, 
                enum=['hourly', 'daily'], 
                required=True
            ),
            openapi.Parameter(
                'utc_offset', openapi.IN_QUERY, 
                description="HH:MM or -HH:MM", 
                type=openapi.TYPE_STRING, 
                required=True
            ),
        ],

        responses={
            200: openapi.Response(
                description='Successful response',
                schema=UserPredictionOutcomeSerializer(many=True)
            ),
            400: 'Invalid Query Parameters'
        }
    )

    def get(self, request):
        user_ids = request.query_params.get('user_ids[]', '')
        start_datetime = request.query_params.get('start_datetime',None)
        end_datetime = request.query_params.get('end_datetime',None)
        resolution = request.query_params.get('resolution',None)
        utc_offset = request.query_params.get('utc_offset',None)

        request_dict = {
        'user_ids' :  list(map(int, user_ids.split(','))),
        'start_datetime' :start_datetime,
        'end_datetime' :end_datetime,
        'resolution' :resolution,
        'utc_offset' :utc_offset,
        }

        serializer = PredictionOutcomeQueryParamsSerializer(data = request_dict)

        if serializer.is_valid(raise_exception = True):
            serializer_data = serializer.validated_data
            user_ids = serializer_data.get('user_ids')
            start_datetime = serializer_data.get('start_datetime')
            end_datetime = serializer_data.get('end_datetime')
            resolution = serializer_data.get('resolution')
            utc_offset = serializer_data.get('utc_offset')

            if utc_offset.startswith('+') or utc_offset.startswith('-'):
                hours, minutes = map(int, utc_offset[1:].split(":"))
            else:
                hours, minutes = map(int, utc_offset.split(":"))
            sign = -1 if utc_offset[0] == '-' else 1
            
            offset = timedelta(hours=sign * hours, minutes=sign * minutes)
            timezone_obj = timezone(offset)  # This will raise an error if it's invalid

            # Attach the offset to the local datetime
            local_start_datetime = start_datetime.replace(tzinfo=timezone_obj)

            # Convert to UTC
            utc_start_datetime = local_start_datetime.astimezone(timezone.utc)


            # Attach the offset to the local datetime
            local_end_datetime = end_datetime.replace(tzinfo=timezone_obj)

            # Convert to UTC
            utc_end_datetime = local_end_datetime.astimezone(timezone.utc)

            predictions = PredictionOutcome.objects.filter(user_id__in = user_ids,
                datetime__gte = utc_start_datetime, datetime__lte = utc_end_datetime,
                resolution = resolution
                ).values('user_id','datetime', 'outcome', 'created_at')

            grouped_outcome_data = []

            for user_id in  user_ids:
                user_prediction = {
                    "user_id": user_id,
                    "prediction_data": predictions.filter(user_id=user_id)
                }
                grouped_outcome_data.append(user_prediction)

            data = UserPredictionOutcomeSerializer(grouped_outcome_data,many=True).data

            return Response(
                {
                    "message": 'Prediction outcomes fetched successfully', 
                    "data": data
                },
                status=200
            )



class RunPredictionView(APIView):

    """
    This API endpoint that allows to trigger prediction 
    based on user, demographics and configuration settings.

    This view handles HTTP POST requests and processes the submitted data 
    using the RunPredictionSerializer to validate the input. 

    Upon successful validation,
    1.will call celery task for running prediction .task will run in background

    Responses:
        - 200: A successful response containing message 'Prediction triggered successfully'.
        - 400: An error response indicating that the provided query parameters are invalid.

    Attributes:
        swagger_auto_schema: Decorator to document the API endpoint using Swagger.
    """

    @swagger_auto_schema(
        request_body=RunPredictionSerializer,
        responses={200: openapi.Response('Success'),
        400: 'Invalid input'}
    )
    def post(self, request):
        serializer = RunPredictionSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            serializer_data = serializer.validated_data
            resolution = serializer_data.get('resolution')
            configuration = serializer_data.get('configuration')
            demographics = serializer_data.get('demographics')
            process_predictions.delay(resolution, configuration, demographics)

            return Response(
                {
                    "message": 'Prediction triggered successfully', 
                    "data": None
                },
                status=200
            )