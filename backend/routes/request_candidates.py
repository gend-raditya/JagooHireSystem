from flask import Blueprint, request, jsonify

request_candidates_bp = Blueprint('request_candidates', __name__)

# dependency injection
mysql = None
token_required = None
role_required = None
log_action = None

def init_request_candidates(mysql_instance, token_func, role_func, log_func):
    global mysql, token_required, role_required, log_action
    mysql = mysql_instance
    token_required = token_func
    role_required = role_func
    log_action = log_func


# ==============================
# LINK REQUEST ↔ CANDIDATE
# ==============================
@request_candidates_bp.route('/request_candidates', methods=['POST'])
def link_request_candidate():
    @token_required
    @role_required(['HCM'])
    def inner(current_user):
        data = request.json or {}
        request_id = data.get('request_id')
        candidate_id = data.get('candidate_id')

        if not request_id or not candidate_id:
            return jsonify({'error': 'wajib diisi'}), 400

        cur = mysql.connection.cursor()

        cur.execute("""
            SELECT id FROM request_candidates
            WHERE request_id=%s AND candidate_id=%s
        """, (request_id, candidate_id))

        if cur.fetchone():
            cur.close()
            return jsonify({'message': 'sudah ada'}), 409

        cur.execute("""
            INSERT INTO request_candidates (request_id, candidate_id, assigned_at)
            VALUES (%s, %s, NOW())
        """, (request_id, candidate_id))

        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], 'assign kandidat', 'request_candidates')
        return jsonify({'message': 'berhasil'}), 201

    return inner()


# ==============================
# GET ALL
# ==============================
@request_candidates_bp.route('/request_candidates', methods=['GET'])
def get_all_request_candidates():
    @token_required
    @role_required(['HCM', 'AM', 'Director'])
    def inner(current_user):
        cur = mysql.connection.cursor()

        cur.execute("""
            SELECT rc.id, r.id, c.name, c.applied_role, r.role,
                   c.email, c.no_telp, c.domisili,
                   r.company_name, r.location, r.work_method,
                   r.work_schedule, r.level, r.duration,
                   r.quantity, r.max_salary, r.current_stage,
                   c.status, rc.assigned_at
            FROM request_candidates rc
            JOIN candidates c ON rc.candidate_id = c.id
            JOIN requests r ON rc.request_id = r.id
            ORDER BY rc.assigned_at DESC
        """)

        rows = cur.fetchall()
        cur.close()

        result = []
        for i, r in enumerate(rows, start=1):
            result.append({
                "no": i,
                "request_candidate_id": r[0],
                "request_id": r[1],
                "nama_kandidat": r[2],
                "role_dilamar": r[3],
                "role_dibutuhkan": r[4],
                "email_kandidat": r[5],
                "no_telp": r[6],
                "domisili": r[7],
                "perusahaan": r[8],
                "lokasi_kerja": r[9],
                "metode_kerja": r[10],
                "jadwal_kerja": r[11],
                "level": r[12],
                "durasi": r[13],
                "kuantitas": r[14],
                "maks_gaji": float(r[15]) if r[15] else None,
                "stage": r[16],
                "status_kandidat": r[17],
                "assigned_at": str(r[18]) if r[18] else None
            })

        return jsonify(result), 200

    return inner()


# ==============================
# GET BY ID
# ==============================
@request_candidates_bp.route('/request_candidates/<int:id>', methods=['GET'])
def get_request_candidate_by_id(id):
    @token_required
    @role_required(['HCM', 'AM', 'Director'])
    def inner(current_user):
        cur = mysql.connection.cursor()

        cur.execute("""
            SELECT 
                rc.id,
                r.id,
                c.id,
                c.name,
                r.role,
                c.applied_role,
                r.current_stage,
                c.status
            FROM request_candidates rc
            JOIN candidates c ON rc.candidate_id = c.id
            JOIN requests r ON rc.request_id = r.id
            WHERE rc.id = %s
        """, (id,))

        row = cur.fetchone()
        cur.close()

        if not row:
            return jsonify({'error': 'Data tidak ditemukan'}), 404

        return jsonify({
            "request_candidate_id": row[0],
            "request_id": row[1],
            "candidate_id": row[2],
            "nama_kandidat": row[3],
            "role_dibutuhkan": row[4],
            "role_dilamar": row[5],
            "stage": row[6],
            "status_kandidat": row[7]
        }), 200

    return inner()


# ==============================
# UPDATE
# ==============================
@request_candidates_bp.route('/request_candidates/<int:id>', methods=['PUT'])
def update_request_candidate(id):
    @token_required
    @role_required(['HCM', 'AM', 'Director'])
    def inner(current_user):
        data = request.get_json()

        request_id = data.get('request_id')
        candidate_id = data.get('candidate_id')

        if not request_id or not candidate_id:
            return jsonify({'message': 'Semua field wajib diisi'}), 400

        cur = mysql.connection.cursor()
        cur.execute("""
            UPDATE request_candidates
            SET request_id = %s, candidate_id = %s
            WHERE id = %s
        """, (request_id, candidate_id, id))

        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], f'Edit request kandidat, id : {id}', 'request candidates')
        return jsonify({'message': 'Berhasil diperbarui'}), 200

    return inner()


# ==============================
# DELETE
# ==============================
@request_candidates_bp.route('/request_candidates/<int:id>', methods=['DELETE'])
def delete_request_candidate(id):
    @token_required
    @role_required(['HCM'])
    def inner(current_user):
        cur = mysql.connection.cursor()

        cur.execute("DELETE FROM request_candidates WHERE id=%s", (id,))
        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], f'Hapus request kandidat, id : {id}', 'request candidates')
        return jsonify({'message': 'Berhasil dihapus'}), 200

    return inner()