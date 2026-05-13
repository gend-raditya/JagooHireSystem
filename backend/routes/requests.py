from flask import Blueprint, request, jsonify

requests_bp = Blueprint('requests', __name__)

mysql = None
token_required = None
role_required = None
log_action = None

def init_requests(mysql_instance, token_func, role_func, log_func):
    global mysql, token_required, role_required, log_action
    mysql = mysql_instance
    token_required = token_func
    role_required = role_func
    log_action = log_func


# ==============================
# REQUESTS
# ==============================

@requests_bp.route('/requests', methods=['GET'])
def get_requests():
    @token_required
    def inner(current_user):
        cur = mysql.connection.cursor()
        cur.execute("""
            SELECT id, role, company_name, duration, quantity, max_salary, location,
                   work_method, work_schedule, est_start_date, level, job_description,
                   current_stage, created_at
            FROM requests ORDER BY created_at DESC
        """)
        rows = cur.fetchall()
        cur.close()

        result = [{
            'id': r[0],
            'role': r[1],
            'company_name': r[2],
            'duration': r[3],
            'quantity': r[4],
            'max_salary': float(r[5]) if r[5] else None,
            'location': r[6],
            'work_method': r[7],
            'work_schedule': r[8],
            'est_start_date': str(r[9]) if r[9] else None,
            'level': r[10],
            'job_description': r[11],
            'current_stage': r[12],
            'created_at': str(r[13])
        } for r in rows]

        return jsonify(result)

    return inner()


@requests_bp.route('/requests', methods=['POST'])
def add_request():
    @token_required
    @role_required(['HCM'])
    def inner(current_user):
        data = request.json or {}

        if not (data.get('role') and data.get('company_name')):
            return jsonify({'message': 'role dan company wajib'}), 400

        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO requests (
                role, company_name, duration, quantity, max_salary, location,
                work_method, work_schedule, est_start_date, level, job_description, current_stage
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (
            data.get('role'),
            data.get('company_name'),
            data.get('duration'),
            data.get('quantity'),
            data.get('max_salary'),
            data.get('location'),
            data.get('work_method'),
            data.get('work_schedule'),
            data.get('est_start_date'),
            data.get('level'),
            data.get('job_description'),
            data.get('current_stage')
        ))

        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], 'tambah request', 'requests')
        return jsonify({'message': 'berhasil tambah'})

    return inner()