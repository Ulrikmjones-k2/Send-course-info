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
        
        # Stop script if status[id] is not 2
        status = payload.get('status', {})
        status_id = status.get('id', None)
        if status_id != 2:
            logging.info(f'[INFO] Skipping processing because status[id] is {status_id} (not 2)')
            return func.HttpResponse(
                json.dumps({'status': 'skipped', 'message': f'Status id is {status_id}, not 2'}),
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
                instructor_email = instructor.get('email', None)
                if instructor_email and instructor_email not in seen_emails:
                    instructors_data.append(instructor)
                    seen_emails.add(instructor_email)

        # Format the data
        try:
            formatted_data = format_data(payload)
            logging.info('[INFO] Data formatted successfully')
        except Exception as e:
            logging.error(f'[ERROR] Failed to format data: {e}')
            return func.HttpResponse(
                json.dumps({'status': 'error', 'message': f'Data formatting failed: {str(e)}'}),
                status_code=500,
                mimetype="application/json"
            )

        # Send email with formatted data
        try:
            email_result = send_email(formatted_data)
            logging.info('[INFO] Email sent successfully')
            return func.HttpResponse(
                json.dumps({'status': 'success', 'message': 'Course info processed and email sent successfully'}),
                status_code=200,
                mimetype="application/json"
            )
        except Exception as e:
            logging.error(f'[ERROR] Failed to send email: {e}')
            return func.HttpResponse(
                json.dumps({'status': 'error', 'message': f'Email sending failed: {str(e)}'}),
                status_code=500,
                mimetype="application/json"
            )

    except Exception as e:
        logging.error(f'[ERROR] Unexpected error: {e}')
        return func.HttpResponse(
            json.dumps({'status': 'error', 'message': f'Internal server error: {str(e)}'}),
            status_code=500,
            mimetype="application/json"
        )