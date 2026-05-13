from flask import Blueprint, request, jsonify

aptitude_bp = Blueprint('aptitude_tests', __name__)

mysql = None
token_required = None
role_required = None
log_action = None


def init_aptitude(mysql_instance, token_func, role_func, log_func):
    global mysql, token_required, role_required, log_action
    mysql = mysql_instance
    token_required = token_func
    role_required = role_func
    log_action = log_func


# =========================================
# Aptitude Tests - Combined View (HCM only)
# =========================================
@aptitude_bp.route('/aptitude_tests/overview', methods=['GET'])
def get_aptitude_overview():

    @token_required
    @role_required(['HCM'])
    def inner(current_user):

        cur = mysql.connection.cursor()

        # BELUM TEST
        cur.execute("""
            SELECT 
                a.id AS aptitude_test_id,
                rc.id AS rc_id,

                a.test_date,
                a.aptitude_score,
                a.motivation,
                a.must_have_skill,
                a.continue_next,
                a.notes,
                a.created_at AS test_created_at,

                rc.request_id,
                rc.candidate_id,

                c.name AS candidate_name,
                c.email AS candidate_email,
                c.no_telp,
                c.domisili,
                c.applied_role,
                c.status AS candidate_status,

                c.hcm_status,
                c.am_status,
                c.director_status,

                r.role AS requested_role,
                r.company_name,
                r.location,
                r.work_method,
                r.work_schedule,
                r.level

            FROM request_candidates rc

            JOIN candidates c
            ON rc.candidate_id = c.id

            JOIN requests r
            ON rc.request_id = r.id

            LEFT JOIN aptitude_tests a
            ON a.request_candidate_id = rc.id

            WHERE a.aptitude_score IS NULL

            ORDER BY rc.id DESC
        """)

        pending = [
            dict(zip([d[0] for d in cur.description], row))
            for row in cur.fetchall()
        ]


        # SUDAH TEST
        cur.execute("""
            SELECT 
                a.id AS aptitude_test_id,
                rc.id AS rc_id,

                a.test_date,
                a.aptitude_score,
                a.motivation,
                a.must_have_skill,
                a.continue_next,
                a.notes,
                a.created_at AS test_created_at,

                rc.request_id,
                rc.candidate_id,

                c.name AS candidate_name,
                c.email AS candidate_email,
                c.no_telp,
                c.domisili,
                c.applied_role,
                c.status AS candidate_status,

                c.hcm_status,
                c.am_status,
                c.director_status,

                r.role AS requested_role,
                r.company_name,
                r.location,
                r.work_method,
                r.work_schedule,
                r.level

            FROM aptitude_tests a

            JOIN request_candidates rc
            ON a.request_candidate_id = rc.id

            JOIN candidates c
            ON rc.candidate_id = c.id

            JOIN requests r
            ON rc.request_id = r.id

            WHERE
                a.test_date IS NOT NULL
                AND a.aptitude_score IS NOT NULL
                AND a.motivation IS NOT NULL
                AND a.must_have_skill IS NOT NULL

            ORDER BY a.created_at DESC
        """)

        done = [
            dict(zip([d[0] for d in cur.description], row))
            for row in cur.fetchall()
        ]

        cur.close()

        return jsonify({
            'pending_aptitude': pending,
            'done_aptitude': done
        }), 200

    return inner()


# ==============================
# Set Schedule
# ==============================
@aptitude_bp.route('/aptitude_tests/schedule', methods=['PATCH'])
def set_aptitude_schedule():

    @token_required
    @role_required(['HCM'])
    def inner(current_user):

        data = request.json or {}

        rc_id = data.get('request_candidate_id')
        test_date = data.get('test_date')

        if not rc_id or not test_date:
            return jsonify({
                'message': 'request_candidate_id dan test_date wajib'
            }), 400

        cur = mysql.connection.cursor()

        cur.execute("""
            SELECT id
            FROM aptitude_tests
            WHERE request_candidate_id=%s
        """, (rc_id,))

        if cur.fetchone():

            cur.execute("""
                UPDATE aptitude_tests
                SET test_date=%s
                WHERE request_candidate_id=%s
            """, (test_date, rc_id))

        else:

            cur.execute("""
                INSERT INTO aptitude_tests
                (
                    request_candidate_id,
                    test_date,
                    created_at
                )
                VALUES
                (
                    %s,
                    %s,
                    NOW()
                )
            """, (rc_id, test_date))

        mysql.connection.commit()
        cur.close()

        log_action(
            current_user['user_id'],
            f'Atur jadwal aptitude test rc_id={rc_id}',
            'aptitude tests'
        )

        return jsonify({
            'message': 'Tanggal tes berhasil diatur'
        }), 200

    return inner()


# ==============================
# CREATE / UPDATE TEST
# ==============================
@aptitude_bp.route('/aptitude_tests', methods=['POST'])
def add_aptitude_test():

    @token_required
    @role_required(['HCM'])
    def inner(current_user):

        data = request.json or {}

        rc_id = data.get('request_candidate_id')

        required = [
            'test_date',
            'aptitude_score',
            'motivation',
            'must_have_skill',
            'continue_next'
        ]

        if not all(data.get(f) for f in required):
            return jsonify({
                'message': 'Semua field wajib diisi'
            }), 400

        cur = mysql.connection.cursor()

        # cek data sudah ada atau belum
        cur.execute("""
            SELECT id
            FROM aptitude_tests
            WHERE request_candidate_id=%s
        """, (rc_id,))

        existing = cur.fetchone()

        # UPDATE
        if existing:

            cur.execute("""
                UPDATE aptitude_tests
                SET
                    test_date=%s,
                    aptitude_score=%s,
                    motivation=%s,
                    must_have_skill=%s,
                    continue_next=%s,
                    notes=%s,
                    created_at=NOW()

                WHERE request_candidate_id=%s
            """, (
                data['test_date'],
                data['aptitude_score'],
                data['motivation'],
                data['must_have_skill'],
                data['continue_next'],
                data.get('notes'),
                rc_id
            ))

        # INSERT
        else:

            cur.execute("""
                INSERT INTO aptitude_tests
                (
                    request_candidate_id,
                    test_date,
                    aptitude_score,
                    motivation,
                    must_have_skill,
                    continue_next,
                    notes,
                    created_at
                )
                VALUES
                (
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    NOW()
                )
            """, (
                rc_id,
                data['test_date'],
                data['aptitude_score'],
                data['motivation'],
                data['must_have_skill'],
                data['continue_next'],
                data.get('notes')
            ))

        # =====================================
        # AUTO UPDATE STATUS HCM
        # =====================================
        cur.execute("""
            UPDATE candidates c

            JOIN request_candidates rc
            ON c.id = rc.candidate_id

            SET c.hcm_status = 'done'

            WHERE rc.id = %s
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
        # CREATE NOTIFICATION FOR AM
        # =====================================
        # =====================================
        # CREATE NOTIFICATIONS (AM & HCM)
        # =====================================
        if candidate:
            candidate_name = candidate[0]

            # 1. Notifikasi untuk AM (Pemberitahuan Tes Teknis)
            cur.execute("""
                INSERT INTO notifications (target_role, title, message)
                VALUES (%s, %s, %s)
            """, (
                'AM', 
                'Technical Test Ready', 
                f'Kandidat {candidate_name} siap untuk tahap technical test.'
            ))

            # 2. Notifikasi untuk HCM (Konfirmasi Penginputan Berhasil)
            cur.execute("""
                INSERT INTO notifications (target_role, title, message)
                VALUES (%s, %s, %s)
            """, (
                'HCM', 
                'Input Berhasil', 
                f'Nilai aptitude untuk {candidate_name} telah berhasil disimpan.'
            ))

            # Simpan semua perubahan sekaligus
            mysql.connection.commit()

        cur.close()

        log_action(
            current_user['user_id'],
            f'Input aptitude test rc_id={rc_id}',
            'aptitude tests'
        )

        return jsonify({
            'message': 'Aptitude test saved successfully'
        }), 201

    return inner()


# ==============================
# GET BY RC ID
# ==============================
@aptitude_bp.route('/aptitude_tests/<int:rc_id>', methods=['GET'])
def get_aptitude_tests(rc_id):

    @token_required
    def inner(current_user):

        cur = mysql.connection.cursor()

        cur.execute("""
            SELECT
                id,
                test_date,
                must_have_skill,
                motivation,
                aptitude_score,
                continue_next,
                notes,
                created_at

            FROM aptitude_tests

            WHERE request_candidate_id=%s
        """, (rc_id,))

        results = []

        for row in cur.fetchall():

            results.append({
                'id': row[0],
                'test_date': str(row[1]) if row[1] else None,
                'must_have_skill': row[2],
                'motivation': row[3],
                'aptitude_score': float(row[4]) if row[4] else None,
                'continue_next': row[5],
                'notes': row[6],
                'created_at': str(row[7])
            })

        cur.close()

        return jsonify(results)

    return inner()


# ==============================
# DELETE
# ==============================
@aptitude_bp.route('/aptitude_tests/<int:test_id>', methods=['DELETE'])
def delete_aptitude_test(test_id):

    @token_required
    @role_required(['HCM'])
    def inner(current_user):

        cur = mysql.connection.cursor()

        cur.execute("""
            SELECT id, request_candidate_id
            FROM aptitude_tests
            WHERE id=%s
        """, (test_id,))

        data = cur.fetchone()

        if not data:
            cur.close()

            return jsonify({
                'message': 'Data tidak ditemukan'
            }), 404

        rc_id = data[1]

        cur.execute("""
            DELETE FROM aptitude_tests
            WHERE id=%s
        """, (test_id,))

        mysql.connection.commit()
        cur.close()

        log_action(
            current_user['user_id'],
            f'Hapus aptitude test rc_id={rc_id}',
            'aptitude tests'
        )

        return jsonify({
            'message': 'Aptitude test berhasil dihapus'
        }), 200

    return inner()