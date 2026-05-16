from rest_framework import serializers
from django.core.validators import RegexValidator

from apps.ai_prediction.models import *


class AddVitalSignDataSerializer(serializers.ModelSerializer):

    class Meta:
        model = UserVitalSigns
        fields = [
            "rr",
            "hr",
            "spo2",
            "body_temp"
        ]


class AddVitalSignSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    data = AddVitalSignDataSerializer()
    datetime = serializers.DateTimeField(
        input_formats=['%Y-%m-%d %H:%M:%S'],
        required=True
    )

class PredictionOutcomeQueryParamsSerializer(serializers.Serializer):
    user_ids = serializers.ListField(
        child=serializers.IntegerField(), 
        required=True
    )
    start_datetime = serializers.DateTimeField(
        format='%Y-%m-%dT%H:%M:%S',
        input_formats=['%Y-%m-%dT%H:%M:%S'],
        required=True
    )
    end_datetime = serializers.DateTimeField(
        format='%Y-%m-%dT%H:%M:%S',
        input_formats=['%Y-%m-%dT%H:%M:%S'],
        required=True
    )
    resolution = serializers.ChoiceField(
        choices=['hourly', 'daily'],
        required=True
    )
    utc_offset = serializers.CharField(
        required=True,
        validators=[
            RegexValidator(
                regex=r'^[+-]?(0[0-9]|1[0-9]):[0-5][0-9]$',
                message='Invalid UTC offset format. Use "HH:MM" or "-HH:MM".'
            )
        ]
    )

    def validate(self, data):

        #Custom validation for date range
        start_datetime = data['start_datetime']
        end_datetime = data['end_datetime']

        if start_datetime > end_datetime:
            raise serializers.ValidationError(
                {"start_datetime" :"start_datetime cannot be later than end_datetime."}
            )

        if end_datetime < start_datetime:
            raise serializers.ValidationError(
                {"end_datetime" :"end_datetime cannot be less than start_datetime."}
            )

        #Custom validation for utc offset
        utc_offset = data['utc_offset']

        if utc_offset.startswith('+') or utc_offset.startswith('-'):
            hours, minutes = map(int, utc_offset[1:].split(":"))
        else:
            hours, minutes = map(int, utc_offset.split(":"))
        sign = -1 if utc_offset[0] == '-' else 1

        # Ensure the offset is within the valid range (-14:00 to +14:00)
        if not (-12 <= hours <= 14):
            raise serializers.ValidationError(
                {"utc_offset" :"UTC offset hours must be between -12 and +14."}
            )

        return data


class PredictionOutcomeDataSerializer(serializers.ModelSerializer):

    class Meta:
        model = PredictionOutcome
        fields = [
            "outcome",
            "datetime",
            "created_at"
        ]


class UserPredictionOutcomeSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    prediction_data = PredictionOutcomeDataSerializer(many=True)


class RunPredictionDemographicsSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    age = serializers.IntegerField()
    gender = serializers.CharField(max_length=6)


class RunPredictionSerializer(serializers.Serializer):
    resolution = serializers.ChoiceField(
        choices=['hourly', 'daily'],
        required=True
    )
    demographics = RunPredictionDemographicsSerializer(many=True)
    configuration = serializers.CharField(max_length=100)