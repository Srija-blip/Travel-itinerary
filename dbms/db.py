import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG

class DB:
    def __init__(self, cfg=DB_CONFIG):
        self.cfg = cfg

    def _connect(self):
        return mysql.connector.connect(
            host=self.cfg.get('host'),
            user=self.cfg.get('user'),
            password=self.cfg.get('password'),
            database=self.cfg.get('database')
        )

    def execute(self, query, params=None, fetch=False):
        conn = None
        try:
            conn = self._connect()
            cur = conn.cursor(dictionary=True)
            cur.execute(query, params or ())
            if fetch:
                result = cur.fetchall()
            else:
                result = None
            conn.commit()
            cur.close()
            return result
        except Error as e:
            print('DB Error:', e)
            raise
        finally:
            if conn:
                conn.close()

    # High-level helpers
    def create_user_if_not_exists(self, name, email):
        q = "SELECT id FROM users WHERE email=%s"
        r = self.execute(q, (email,), fetch=True)
        if r:
            return r[0]['id']
        q = "INSERT INTO users (name, email) VALUES (%s, %s)"
        self.execute(q, (name, email))
        r = self.execute("SELECT id FROM users WHERE email=%s", (email,), fetch=True)
        return r[0]['id']

    def create_itinerary(self, user_id, title, start_date=None, end_date=None, notes=None):
        q = "INSERT INTO itineraries (user_id, title, start_date, end_date, notes) VALUES (%s,%s,%s,%s,%s)"
        self.execute(q, (user_id, title, start_date, end_date, notes))
        r = self.execute("SELECT LAST_INSERT_ID() AS id", fetch=True)
        return r[0]['id']

    def list_itineraries(self, user_id=None):
        if user_id:
            q = "SELECT * FROM itineraries WHERE user_id=%s ORDER BY created_at DESC"
            return self.execute(q, (user_id,), fetch=True)
        return self.execute("SELECT * FROM itineraries ORDER BY created_at DESC", fetch=True)

    def add_destination(self, itinerary_id, name, arrival_date=None, departure_date=None, notes=None):
        q = "INSERT INTO destinations (itinerary_id, name, arrival_date, departure_date, notes) VALUES (%s,%s,%s,%s,%s)"
        self.execute(q, (itinerary_id, name, arrival_date, departure_date, notes))
        r = self.execute("SELECT LAST_INSERT_ID() AS id", fetch=True)
        return r[0]['id']

    def list_destinations(self, itinerary_id):
        q = "SELECT * FROM destinations WHERE itinerary_id=%s ORDER BY arrival_date"
        return self.execute(q, (itinerary_id,), fetch=True)

    def add_accommodation(self, destination_id, name, checkin=None, checkout=None, address=None, price=None, notes=None):
        q = "INSERT INTO accommodations (destination_id, name, checkin, checkout, address, price, notes) VALUES (%s,%s,%s,%s,%s,%s,%s)"
        self.execute(q, (destination_id, name, checkin, checkout, address, price, notes))

    def add_activity(self, destination_id, title, activity_date=None, duration=None, cost=None, notes=None):
        q = "INSERT INTO activities (destination_id, title, activity_date, duration_minutes, cost, notes) VALUES (%s,%s,%s,%s,%s,%s)"
        self.execute(q, (destination_id, title, activity_date, duration, cost, notes))

    def get_itinerary_details(self, itinerary_id):
        it_q = "SELECT * FROM itineraries WHERE id=%s"
        it = self.execute(it_q, (itinerary_id,), fetch=True)
        if not it:
            return None
        it = it[0]
        dests = self.execute("SELECT * FROM destinations WHERE itinerary_id=%s ORDER BY arrival_date", (itinerary_id,), fetch=True)
        for d in dests:
            d['accommodations'] = self.execute("SELECT * FROM accommodations WHERE destination_id=%s", (d['id'],), fetch=True)
            d['activities'] = self.execute("SELECT * FROM activities WHERE destination_id=%s", (d['id'],), fetch=True)
        it['destinations'] = dests
        return it