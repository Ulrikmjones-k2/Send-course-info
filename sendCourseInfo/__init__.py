import azure.functions as func
import json
import logging
import sys
import os

# Add the parent directory to sys.path to import your modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from format import format_data
from sendEmail import send_email

def main(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('Python HTTP trigger function processed a request.')

    try:
        # Get JSON data from the request
        try:
            req_body = req.get_json()
            logging.info('[INFO] Webhook received')
        except Exception as e:
            logging.error(f'[ERROR] Failed to parse JSON from request: {e}')
            return func.HttpResponse(
                json.dumps({'status': 'error', 'message': 'Invalid JSON'}),
                status_code=400,
                mimetype="application/json"
            )

        payload = req_body.get('payload', {})
        
        # Check payload_changes for status\/id change to 2
        payload_changes = req_body.get('payload_changes', [])
        status_changed_to_2 = False
        
        for change in payload_changes:
            if change.get('key') == 'status\/id' and change.get('to') == 2:
                status_changed_to_2 = True
                break
        
        if not status_changed_to_2:
            logging.info('[INFO] Skipping processing because status/id did not change to 2 in payload_changes')
            return func.HttpResponse(
                json.dumps({'status': 'skipped', 'message': 'Status id did not change to 2'}),
                status_code=200,
                mimetype="application/json"
            )
        
        logging.info(f'[DEBUG] Payload keys: {list(payload.keys())}')
        coursedate_id = payload.get('coursedate_id', None)
        title = payload.get('title', None)
        start_at = payload.get('start_at', None)
        end_at = payload.get('end_at', None)
        start_time_at = payload.get('start_time_at', None)
        end_time_at = payload.get('end_time_at', None)
        course_id = payload.get('course_id', None)
        logging.info(f'[INFO] Course info: id={coursedate_id}, title={title}, start={start_at}, end={end_at}')

        custom_properties = payload.get('custom_properties', {})
        avdeling = custom_properties.get('avdeling', None)
        test_p_dato = custom_properties.get('test_p_dato', None)
        logging.info(f'[INFO] Custom properties: avdeling={avdeling}, test_p_dato={test_p_dato}')

        course = payload.get('course', {})
        lesson_hours = course.get('lessons_hours', None)
        logging.info(f'[INFO] Lesson hours: {lesson_hours}')

        instructors_data = []
        seen_emails = set()
        gatherings = payload.get('gatherings', [])
        logging.info(f'[INFO] Found {len(gatherings)} gatherings in payload')
        for idx, gathering in enumerate(gatherings):
            instructors = gathering.get('instructors', [])
            logging.info(f'[DEBUG] Gathering {idx+1}: {len(instructors)} instructors')
            for instructor in instructors:
                name = instructor.get('name')
                email = instructor.get('email')
                if not email:
                    logging.warning(f'[WARNING] Instructor {name} has no email, skipping.')
                    continue
                if email in seen_emails:
                    logging.debug(f'[DEBUG] Duplicate instructor email found: {email}, skipping.')
                    continue
                logging.info(f'[INFO] Adding instructor: name={name}, email={email}')
                instructor_data = {
                    'name': name,
                    'email': email
                }
                instructors_data.append(instructor_data)
                seen_emails.add(email)

        data = {
            'coursedate_id': str(coursedate_id),
            'title': str(title),
            'start_at': start_at,
            'end_at': end_at,
            'start_time_at': str(start_time_at),
            'end_time_at': str(end_time_at),
            'course_id': str(course_id),
            'avdeling': str(avdeling),
            'test_p_dato': str(test_p_dato),
            'lesson_hours': str(lesson_hours),
            'instructors': instructors_data
        }

        try:
            format_data(data)
        except Exception as e:
            logging.error(f'[ERROR] Exception in format_data: {e}')
            return func.HttpResponse(
                json.dumps({'status': 'error', 'message': str(e)}),
                status_code=500,
                mimetype="application/json"
            )

        logging.info('[INFO] Data formatted and emails processed successfully.')
        return func.HttpResponse(
            json.dumps({'status': 'success'}),
            status_code=202,
            mimetype="application/json"
        )

    except Exception as e:
        logging.error(f'[ERROR] Unexpected error: {e}')
        return func.HttpResponse(
            json.dumps({'status': 'error', 'message': f'Internal server error: {str(e)}'}),
            status_code=500,
            mimetype="application/json"
        )