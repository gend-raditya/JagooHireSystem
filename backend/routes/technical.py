from flask import Blueprint, request, jsonify

technical_bp = Blueprint('technical_tests', __name__)

# dependency (akan diisi dari app.py)
mysql = None
token_required = None
role_required = None
log_action = None


# ==============================
# INIT (WAJIB DIPANGGIL DI app.py)
# ==============================
def init_technical(mysql_instance, token_func, role_func, log_func):
    global mysql, token_required, role_required, log_action
    mysql = mysql_instance
    token_required = token_func
    role_required = role_func
    log_action = log_func


# ==============================
# Technical Tests - Combined View
# ==============================
@technical_bp.route('/technical_tests/overview', methods=['GET'])
def get_technical_overview():
    @token_required
    @role_required(['AM'])
    def inner(current_user):
        cur = mysql.connection.cursor()

        # BELUM TEST
        cur.execute("""
            SELECT 
                a.id AS aptitude_test_id,
                a.request_candidate_id,
                t.test_date,
                a.must_have_skill,
                a.motivation,
                a.aptitude_score,
                a.continue_next,
                a.notes,
                a.created_at AS test_created_at,
                rc.id AS rc_id,
                rc.request_id,
                rc.candidate_id,
                c.name AS candidate_name,
                c.email AS candidate_email,
                c.no_telp,
                c.domisili,
                c.applied_role,
                c.status AS candidate_status,
                r.role AS requested_role,
                r.company_name,
                r.location,
                r.work_method,
                r.work_schedule,
                r.level
            FROM aptitude_tests a
            JOIN request_candidates rc ON a.request_candidate_id = rc.id
            JOIN candidates c ON rc.candidate_id = c.id
            JOIN requests r ON rc.request_id = r.id
            LEFT JOIN technical_tests t ON t.request_candidate_id = a.request_candidate_id
            WHERE 
                t.domain12_score IS NULL 
                AND a.continue_next = 'ya'
            ORDER BY a.created_at DESC
        """)
        pending = [dict(zip([d[0] for d in cur.description], row)) for row in cur.fetchall()]

        # SUDAH TEST
        cur.execute("""
            SELECT
                t.id AS technical_test_id,
                t.request_candidate_id,
                t.test_date,
                t.aptitude_score,
                t.domain12_score,
                t.stack_eval,
                t.portfolio_eval,
                t.continue_next,
                t.notes,
                t.created_at AS test_created_at,
                rc.id AS rc_id,
                rc.request_id,
                rc.candidate_id,
                c.name AS candidate_name,
                c.email AS candidate_email,
                c.no_telp,
                c.domisili,
                c.applied_role,
                c.status AS candidate_status,
                r.role AS requested_role,
                r.company_name,
                r.location,
                r.work_method,
                r.work_schedule,
                r.level
            FROM technical_tests t
            JOIN request_candidates rc ON t.request_candidate_id = rc.id
            JOIN candidates c ON rc.candidate_id = c.id
            JOIN requests r ON rc.request_id = r.id
            WHERE 
                t.test_date IS NOT NULL
                AND t.domain12_score IS NOT NULL
                AND t.stack_eval IS NOT NULL
                AND t.portfolio_eval IS NOT NULL
            ORDER BY t.created_at DESC
        """)
        done = [dict(zip([d[0] for d in cur.description], row)) for row in cur.fetchall()]

        cur.close()

        return jsonify({
            'pending_technical': pending,
            'done_technical': done
        }), 200

    return inner()


# ==============================
# Set Schedule
# ==============================
@technical_bp.route('/technical_tests/schedule', methods=['PATCH'])
def set_technical_schedule():
    @token_required
    @role_required(['AM'])
    def inner(current_user):
        data = request.json or {}
        rc_id = data.get('rc_id')
        test_date = data.get('test_date')

        if not rc_id or not test_date:
            return jsonify({'message': 'rc_id dan test_date wajib diisi'}), 400

        cur = mysql.connection.cursor()

        cur.execute("SELECT id FROM technical_tests WHERE request_candidate_id=%s", (rc_id,))

        if cur.fetchone():
            cur.execute("UPDATE technical_tests SET test_date=%s WHERE request_candidate_id=%s",
                        (test_date, rc_id))
        else:
            cur.execute("""
                INSERT INTO technical_tests (request_candidate_id, test_date, created_at)
                VALUES (%s, %s, NOW())
            """, (rc_id, test_date))

        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], f'Atur jadwal, request kandidat id: {rc_id}', 'technical tests')
        return jsonify({'message': 'Tanggal tes berhasil diatur'}), 200

    return inner()


# ==============================
# Create / Update Technical Test
# ==============================
@technical_bp.route('/technical_tests', methods=['POST'])
def add_technical_test():
    @token_required
    @role_required(['AM'])
    def inner(current_user):
        data = request.json or {}
        rc_id = data.get('rc_id')

        required = ['test_date', 'domain12_score', 'stack_eval', 'portfolio_eval', 'continue_next']
        if not all(data.get(f) for f in required):
            return jsonify({'message': 'Semua field wajib diisi'}), 400

        cur = mysql.connection.cursor()

        # ambil aptitude_score
        cur.execute("""
            SELECT aptitude_score
            FROM aptitude_tests
            WHERE request_candidate_id = %s
            ORDER BY id DESC
            LIMIT 1
        """, (rc_id,))
        row = cur.fetchone()
        aptitude_score = row[0] if row else None

        # cek existing
        cur.execute("SELECT id FROM technical_tests WHERE request_candidate_id=%s", (rc_id,))

        if cur.fetchone():
            cur.execute("""
                UPDATE technical_tests SET
                    test_date=%s, aptitude_score=%s, domain12_score=%s,
                    stack_eval=%s, portfolio_eval=%s, continue_next=%s, notes=%s, created_at=NOW()
                WHERE request_candidate_id=%s
            """, (data['test_date'], aptitude_score, data['domain12_score'],
                  data['stack_eval'], data['portfolio_eval'], data['continue_next'],
                  data.get('notes'), rc_id))
        else:
            cur.execute("""
                INSERT INTO technical_tests (
                    request_candidate_id, test_date, aptitude_score, domain12_score,
                    stack_eval, portfolio_eval, continue_next, notes, created_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())
            """, (rc_id, data['test_date'], aptitude_score, data['domain12_score'],
                  data['stack_eval'], data['portfolio_eval'], data['continue_next'],
                  data.get('notes')))

        mysql.connection.commit()

        # update status kandidat
        if data['continue_next'] == 'ya':
            cur.execute("""
                UPDATE candidates c
                JOIN request_candidates rc ON c.id = rc.candidate_id
                SET c.status = 'Few Weeks'
                WHERE rc.id=%s
            """, (rc_id,))
            mysql.connection.commit()

        # =====================================
        # GET CANDIDATE NAME
        # =====================================
        cur.execute("""
            SELECT c.name
            FROM candidates c
            JOIN request_candidates rc
            ON c.id = rc.candidate_id
            WHERE rc.id = %s
        """, (rc_id,))

        candidate = cur.fetchone()

        # =====================================
        # CREATE NOTIFICATIONS (AM & Director)
        # =====================================
        if candidate:
            candidate_name = candidate[0]

            # 1. Notifikasi untuk Director (Pemberitahuan Professional Test)
            cur.execute("""
                INSERT INTO notifications (target_role, title, message)
                VALUES (%s, %s, %s)
            """, (
                'Director', 
                'Professional Test Ready', 
                f'Kandidat {candidate_name} siap untuk tahap professional test.'
            ))

            # 2. Notifikasi untuk AM (Konfirmasi Penginputan Berhasil)
            cur.execute("""
                INSERT INTO notifications (target_role, title, message)
                VALUES (%s, %s, %s)
            """, (
                'AM', 
                'Input Berhasil', 
                f'Nilai technical untuk {candidate_name} telah berhasil disimpan.'
            ))

            # Simpan semua perubahan sekaligus
            mysql.connection.commit()

        cur.close()

        log_action(current_user['user_id'], f'Penilaian, request kandidat id : {rc_id}', 'technical tests')
        return jsonify({'message': 'Technical test saved successfully'}), 201

    return inner()


# ==============================
# Get Technical Test by RC ID
# ==============================
@technical_bp.route('/technical_tests/<int:rc_id>', methods=['GET'])
def get_technical_tests(rc_id):
    @token_required
    def inner(current_user):
        cur = mysql.connection.cursor()

        cur.execute("""
            SELECT id, test_date, aptitude_score, domain12_score, stack_eval,
                   portfolio_eval, continue_next, notes, created_at
            FROM technical_tests
            WHERE request_candidate_id=%s
        """, (rc_id,))

        results = []
        for row in cur.fetchall():
            results.append({
                'id': row[0],
                'test_date': str(row[1]) if row[1] else None,
                'aptitude_score': float(row[2]) if row[2] is not None else None,
                'domain12_score': float(row[3]) if row[3] is not None else None,
                'stack_eval': row[4],
                'portfolio_eval': row[5],
                'continue_next': row[6],
                'notes': row[7],
                'created_at': str(row[8])
            })

        cur.close()
        return jsonify(results)

    return inner()


# ==============================
# Delete Technical Test
# ==============================
@technical_bp.route('/technical_tests/<int:test_id>', methods=['DELETE'])
def delete_technical_test(test_id):
    @token_required
    @role_required(['AM'])
    def inner(current_user):
        cur = mysql.connection.cursor()

        cur.execute("SELECT id FROM technical_tests WHERE id=%s", (test_id,))
        if not cur.fetchone():
            cur.close()
            return jsonify({'message': 'Data tidak ditemukan'}), 404

        cur.execute("DELETE FROM technical_tests WHERE id=%s", (test_id,))
        mysql.connection.commit()
        cur.close()

        log_action(current_user['user_id'], f'Hapus data penilaian, id : {test_id}', 'technical tests')
        return jsonify({'message': 'Technical test berhasil dihapus'}), 200

    return inner()