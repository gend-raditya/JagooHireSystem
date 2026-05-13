from flask import Blueprint, request, jsonify

candidates_bp = Blueprint('candidates', __name__)

mysql = None
token_required = None
role_required = None
log_action = None

def init_candidates(mysql_instance, token_func, role_func, log_func):
    global mysql, token_required, role_required, log_action
    mysql = mysql_instance
    token_required = token_func
    role_required = role_func
    log_action = log_func


# ==============================
# CANDIDATES
# ==============================

@candidates_bp.route('/candidates', methods=['POST'])
def add_candidate():
    @token_required
    @role_required(['HCM'])
    def inner(current_user):
        data = request.json or {}
        name = data.get('name')
        email = data.get('email')
        phone = data.get('no_telp')
        domisili = data.get('domisili')
        applied_role = data.get('applied_role')
        status = data.get('status', 'Unconfirmed')

        if not (name and email and phone and domisili):
            return jsonify({'message': 'Name, email, phone, dan domisili wajib diisi'}), 400

        allowed_status = ['FCFS','Unconfirmed','Not Available','Onboarding','ASAP','Few Weeks','1 Month Notice','2 Month Notice']
        if status not in allowed_status:
            return jsonify({'message': 'Status tidak valid'}), 400

        cur = mysql.connection.cursor()

        cur.execute("SELECT id FROM candidates WHERE email=%s OR no_telp=%s", (email, phone))
        if cur.fetchone():
            cur.close()
            return jsonify({'message': 'Data sudah ada'}), 400

        cur.execute("""
            INSERT INTO candidates (name, email, no_telp, domisili, applied_role, status, created_at)
            VALUES (%s,%s,%s,%s,%s,%s,NOW())
        """, (name, email, phone, domisili, applied_role, status))

        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], f'tambah kandidat {name}', 'candidates')
        return jsonify({'message': 'Kandidat berhasil ditambahkan'})
    
    return inner()


@candidates_bp.route('/candidates', methods=['GET'])
def get_candidates():
    @token_required
    def inner(current_user):
        cur = mysql.connection.cursor()
        cur.execute("""
            SELECT id, name, email, no_telp, domisili, applied_role,
            status, hcm_status, am_status, director_status, created_at
            FROM candidates ORDER BY created_at DESC
        """)
        data = cur.fetchall()
        cur.close()

        result = [{
            'id': c[0],
            'name': c[1],
            'email': c[2],
            'phone': c[3],
            'domisili': c[4],
            'applied_role': c[5],
            'status': c[6],
            'hcm_status': c[7],
            'am_status': c[8],
            'director_status': c[9],    
            'created_at': str(c[10])
        } for c in data]

        return jsonify(result)

    return inner()


@candidates_bp.route('/candidates/<int:id>', methods=['PUT'])
def update_candidate(id):
    @token_required
    @role_required(['HCM'])
    def inner(current_user):
        data = request.json or {}

        allowed_status = ['FCFS','Unconfirmed','Not Available','Onboarding','ASAP','Few Weeks','1 Month Notice','2 Month Notice']
        if data.get('status') not in allowed_status:
            return jsonify({'message': 'Status tidak valid'}), 400

        cur = mysql.connection.cursor()

        cur.execute("""
            UPDATE candidates
            SET name=%s, email=%s, no_telp=%s, domisili=%s, applied_role=%s, status=%s
            WHERE id=%s
        """, (
            data.get('name'),
            data.get('email'),
            data.get('phone'),
            data.get('domisili'),
            data.get('applied_role'),
            data.get('status'),
            id
        ))

        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], f'update kandidat id={id}', 'candidates')
        return jsonify({'message': 'Berhasil update'})

    return inner()


@candidates_bp.route('/candidates/<int:id>', methods=['DELETE'])
def delete_candidate(id):
    @token_required
    @role_required(['HCM'])
    def inner(current_user):
        cur = mysql.connection.cursor()
        cur.execute("DELETE FROM candidates WHERE id=%s", (id,))
        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], f'hapus kandidat id={id}', 'candidates')
        return jsonify({'message': 'Berhasil hapus'})

    return inner()  