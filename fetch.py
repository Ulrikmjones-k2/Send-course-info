from flask import Flask, request, jsonify
import logging
from format import format_data
 
app = Flask(__name__)
 
@app.route('/webhook', methods=['POST'])
def webhook():

    try:
        data = request.get_json()
        print('[INFO] Webhook received')
        logging.info('[INFO] Webhook received')
    except Exception as e:
        print(f'[ERROR] Failed to parse JSON from request: {e}')
        logging.error(f'[ERROR] Failed to parse JSON from request: {e}')
        return jsonify({'status': 'error', 'message': 'Invalid JSON'}), 400

    payload = data.get('payload', {})
    
    # Check payload_changes for status\/id change to 2
    payload_changes = data.get('payload_changes', [])
    status_changed_to_2 = False
    
    for change in payload_changes:
        if change.get('key') == 'status\/id' and change.get('to') == 2:
            status_changed_to_2 = True
            break
    
    if not status_changed_to_2:
        print('[INFO] Skipping processing because status/id did not change to 2 in payload_changes')
        logging.info('[INFO] Skipping processing because status/id did not change to 2 in payload_changes')
        return jsonify({'status': 'skipped', 'message': 'Status id did not change to 2'}), 200
    
    print(f'[DEBUG] Payload keys: {list(payload.keys())}')
    logging.debug(f'[DEBUG] Payload keys: {list(payload.keys())}')
    coursedate_id = payload.get('coursedate_id', None)
    title = payload.get('title', None)
    start_at = payload.get('start_at', None)
    end_at = payload.get('end_at', None)
    start_time_at = payload.get('start_time_at', None)
    end_time_at = payload.get('end_time_at', None)
    course_id = payload.get('course_id', None)
    print(f'[INFO] Course info: id={coursedate_id}, title={title}, start={start_at}, end={end_at}')
    logging.info(f'[INFO] Course info: id={coursedate_id}, title={title}, start={start_at}, end={end_at}')

    custom_properties = payload.get('custom_properties', {})
    avdeling = custom_properties.get('avdeling', None)
    test_p_dato = custom_properties.get('test_p_dato', None)
    print(f'[INFO] Custom properties: avdeling={avdeling}, test_p_dato={test_p_dato}')
    logging.info(f'[INFO] Custom properties: avdeling={avdeling}, test_p_dato={test_p_dato}')

    course = payload.get('course', {})
    lesson_hours = course.get('lessons_hours', None)
    print(f'[INFO] Lesson hours: {lesson_hours}')
    logging.info(f'[INFO] Lesson hours: {lesson_hours}')

    instructors_data = []
    seen_emails = set()
    gatherings = payload.get('gatherings', [])
    print(f'[INFO] Found {len(gatherings)} gatherings in payload')
    logging.info(f'[INFO] Found {len(gatherings)} gatherings in payload')
    for idx, gathering in enumerate(gatherings):
        instructors = gathering.get('instructors', [])
        print(f'[DEBUG] Gathering {idx+1}: {len(instructors)} instructors')
        logging.debug(f'[DEBUG] Gathering {idx+1}: {len(instructors)} instructors')
        for instructor in instructors:
            name = instructor.get('name')
            email = instructor.get('email')
            if not email:
                print(f'[WARNING] Instructor {name} has no email, skipping.')
                logging.warning(f'[WARNING] Instructor {name} has no email, skipping.')
                continue
            if email in seen_emails:
                print(f'[DEBUG] Duplicate instructor email found: {email}, skipping.')
                logging.debug(f'[DEBUG] Duplicate instructor email found: {email}, skipping.')
                continue
            print(f'[INFO] Adding instructor: name={name}, email={email}')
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
        print(f'[ERROR] Exception in format_data: {e}')
        logging.error(f'[ERROR] Exception in format_data: {e}')
        return jsonify({'status': 'error', 'message': str(e)}), 500

    print('[INFO] Data formatted and emails processed successfully.')
    logging.info('[INFO] Data formatted and emails processed successfully.')
    return jsonify({'status': 'success'}), 202
 
if __name__ == '__main__':
    app.run(port=3000)