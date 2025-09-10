from sendEmail import send_email
from babel.dates import format_date
import datetime
import logging
from connection import DatabaseConnection

def format_data(data):
    """
    Format the incoming data.
    """
    # Format test_p_dato to standardized weekday names
    weekday_map = {
        'man': 'Mandager', 'mandag': 'Mandager', 'mandager': 'Mandager',
        'tir': 'Tirsdager', 'tirsdag': 'Tirsdager', 'tirsdager': 'Tirsdager',
        'ons': 'Onsdager', 'onsdag': 'Onsdager', 'onsdager': 'Onsdager',
        'tor': 'Torsdager', 'torsdag': 'Torsdager', 'torsdager': 'Torsdager',
        'fre': 'Fredager', 'fredag': 'Fredager', 'fredager': 'Fredager',
        'lør': 'Lørdager', 'lørdag': 'Lørdager', 'lørdager': 'Lørdager',
        'søn': 'Søndager', 'søndag': 'Søndager', 'søndager': 'Søndager'
    }
    if 'test_p_dato' in data and data['test_p_dato']:
        raw_days = data['test_p_dato'].lower().replace(' ', '').split('+')
        formatted_days = []
        for day in raw_days:
            formatted = weekday_map.get(day, day)
            formatted_days.append(formatted)
        data['test_p_dato'] = ', '.join(formatted_days)
        print('Formatted test_p_dato:', data['test_p_dato'])
        logging.info('Formatted test_p_dato: %s', data['test_p_dato'])

    # Update coursedate_id for long-term courses
    if data['course_id'] == "49019":
        data['coursedate_id'] = data['coursedate_id'] + "-1"
        print('Updated coursedate_id for course 49019:', data['coursedate_id'])
        logging.info('Updated coursedate_id for course 49019: %s', data['coursedate_id'])

    # Map avdeling number to location name
    avdeling_map = {
        "203": "Tønsberg",
        "204": "Porsgrunn",
        "210": "Drammen",
        "220": "Sandvika",
        "221": "Oslo, Bryn",
        "222": "Fredrikstad",
        "231": "Bergen",
        "241": "Trondheim",
        "251": "Nettundervisning"
    }
    if 'avdeling' not in data or data['avdeling'] not in avdeling_map:
        print('Avdeling not in list, exiting function.')
        logging.warning('Avdeling not in list, exiting function.')
        return
    data['avdeling'] = avdeling_map[data['avdeling']]
    print('Mapped avdeling:', data['avdeling'])
    logging.info('Mapped avdeling: %s', data['avdeling'])
        
    # Format dates
    date_obj = datetime.datetime.strptime(data['start_at'], "%Y-%m-%d").date()
    data['start_at'] = format_date(date_obj, format='d. MMM yyyy', locale='nb')
    print('Formatted start_at:', data['start_at'])
    logging.info('Formatted start_at: %s', data['start_at'])
    date_obj = datetime.datetime.strptime(data['end_at'], "%Y-%m-%d").date()
    data['end_at'] = format_date(date_obj, format='d. MMM yyyy', locale='nb')
    print('Formatted end_at:', data['end_at'])
    logging.info('Formatted end_at: %s', data['end_at'])

    # Format time
    data['start_time_at'] = data['start_time_at'].rsplit(':', 1)[0]
    print('Formatted start_time_at:', data['start_time_at'])
    logging.info('Formatted start_time_at: %s', data['start_time_at'])
    data['end_time_at'] = data['end_time_at'].rsplit(':', 1)[0]
    print('Formatted end_time_at:', data['end_time_at'])
    logging.info('Formatted end_time_at: %s', data['end_time_at'])
    data['time'] = f"{data['start_time_at']}-{data['end_time_at']}"

    # Send email for each instructor only if info_sent is not already set (NULL)
    db = DatabaseConnection()
    conn = db.get_connection()
    cursor = conn.cursor()
    # Get coursedate_id once for the whole course
    cursor.execute("SELECT id FROM office_groups WHERE coursedate_id = ?", data['coursedate_id'])
    coursedate_row = cursor.fetchone()
    if not coursedate_row:
        print(f"Coursedate with coursedate_id {data['coursedate_id']} not found. Skipping all instructors for this course.")
        logging.warning("Coursedate with coursedate_id %s not found. Skipping all instructors for this course.", data['coursedate_id'])
        cursor.close()
        conn.close()
        return
    db_coursedate_id = coursedate_row[0]

    for instructor in data['instructors']:
        print('Formatted instructor:', instructor)
        logging.info('Formatted instructor: %s', instructor)
        data['current_instructor'] = instructor
        # Get instructor_id
        cursor.execute("SELECT id FROM office_users WHERE email = ? AND user_type = 'Instructor'", instructor['email'])
        instructor_row = cursor.fetchone()
        if not instructor_row:
            print(f"Instructor with email {instructor['email']} not found.")
            logging.warning("Instructor with email %s not found.", instructor['email'])
            continue
        instructor_id = instructor_row[0]
        # Check info_sent 
        cursor.execute("SELECT info_sent FROM office_group_members WHERE office_group_id = ? AND office_user_id = ? AND member_role = ?", db_coursedate_id, instructor_id, 'Owner')
        info_sent_row = cursor.fetchone()
        if info_sent_row and info_sent_row[0] is not None:
            print(f"Info already sent for instructor_id {instructor_id} and office_group_id {db_coursedate_id} at {info_sent_row[0]}. Skipping email.")
            logging.info("Info already sent for instructor_id %s and office_group_id %s at %s. Skipping email.", instructor_id, db_coursedate_id, info_sent_row[0])
            continue
        # Send email
        email_sent = send_email(data)
        if email_sent:
            current_timestamp = datetime.datetime.now()
            cursor.execute(
                "UPDATE office_group_members SET info_sent = ? WHERE office_group_id = ? AND office_user_id = ? AND member_role = ?",
                current_timestamp, db_coursedate_id, instructor_id, 'Owner'
            )
            conn.commit()
            print(f"Updated info_sent to {current_timestamp} for instructor_id {instructor_id} and office_group_id {db_coursedate_id}.")
            logging.info("Updated info_sent to %s for instructor_id %s and office_group_id %s.", current_timestamp, instructor_id, db_coursedate_id)
    cursor.close()
    conn.close()
    return True
