import os
from typing import List, Dict

from celery import shared_task
import pandas as pd
from django.conf import settings
from datetime import datetime, timezone, timedelta
from django.db.models import Q
import logging

from respml.utils.utils_f import parse_config
from respml import pipeline

from .models import UserVitalSigns, PredictionOutcome

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def process_predictions(self, resolution: str, configuration: str, demographics: List[Dict]) -> None:  

    current_time = datetime.now(timezone.utc)
    if resolution == "hourly":
        from_time = current_time - timedelta(hours=2)
    else:
        from_time = current_time - timedelta(hours=24)
    user_ids = [int(user['user_id']) for user in demographics]

    vital_signs_data = UserVitalSigns.objects.filter(
        Q(user_id__in=user_ids) &
        Q(datetime__range=(from_time, current_time))
    ).values('user_id', 'datetime', 'hr', 'spo2', 'rr').order_by('datetime')

    csv_data = []
    for entry in vital_signs_data:
        user_info = next((user for user in demographics if int(user['user_id']) == entry['user_id']), None)
        if user_info:
            csv_row = {
                'LinkedCaseID': f'C{entry["user_id"]}',
                'Created Date': entry['datetime'].strftime('%Y-%m-%d %H:%M:%S'),
                'KeyID': entry['user_id'],
                'Gender': user_info['gender'],
                'Age': user_info['age'],
                'Heart Rate BPM for Nurse Charting Vital Signs': entry['hr'],
                'O2 Saturation for Nurse Charting Vital Signs': entry['spo2'],
                'Respiration Breadths Per Min for Nurse Charting Vital Signs': entry['rr']
            }
            csv_data.append(csv_row)
    df = pd.DataFrame(csv_data)
    df['Created Date'] = pd.to_datetime(df['Created Date'])
    df['hour'] = df['Created Date'].dt.hour
    df['date'] = df['Created Date'].dt.date
    csv_data_median = df.groupby(['LinkedCaseID', 'KeyID', 'date', 'hour']).agg({
        'Heart Rate BPM for Nurse Charting Vital Signs': 'median',
        'O2 Saturation for Nurse Charting Vital Signs': 'median',
        'Respiration Breadths Per Min for Nurse Charting Vital Signs': 'median'
        }).reset_index()

    if not csv_data_median.empty:
        timestamp = datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')
        file_name = f"3vitals_{timestamp}.csv"
        directory = "pipeline" 
        os.makedirs(directory, exist_ok=True)
        file_path = os.path.join(directory, file_name)
        df.to_csv(file_path, index=False)

        project_root = os.path.dirname(settings.BASE_DIR) 
        config = parse_config(f'{project_root}/{configuration}')
        config["load"]["params"]["data_path"] = f'{project_root}/pipeline/{file_name}'
        predict = pipeline.predict(config, save=False)
        predict_set = predict[-1]
        case_ids = predict_set.get_ehr_attr("case_id")
        df_output = pd.DataFrame()
        for case_id in case_ids:
            df = pd.DataFrame(
                {
                    "timestamp": predict_set[case_id].ml_timestamp,
                    "prediction": predict_set[case_id].ml_prob,
                }
            )
            df["LinkedCaseID"] = case_id
            df_output = pd.concat([df_output, df], ignore_index=True)

        os.remove(file_path)
        if not df_output.empty:
            latest_entry = df_output.iloc[0]
            user_id = int(latest_entry['LinkedCaseID'][1:])
            prediction_value = round(float(latest_entry['prediction']), 3)
            prediction_timestamp = latest_entry['timestamp']
            prediction_outcome = PredictionOutcome(
                user_id=user_id,
                outcome=prediction_value,
                resolution=resolution,
                datetime=prediction_timestamp
            )
            prediction_outcome.save()
            logging.info(f'Prediction outcome for user {user_id} was successfully created.')
        else:
            logging.info('No prediction outcomes to create.')
    else:
        logging.info('No data available.')
