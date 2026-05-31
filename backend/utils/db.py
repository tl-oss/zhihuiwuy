import pymysql
from config import Config


class DB:
    def __init__(self):
        self.conn = None
        self.cursor = None

    def connect(self):
        self.conn = pymysql.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        self.cursor = self.conn.cursor()

    def disconnect(self):
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()

    def execute(self, sql, params=None):
        try:
            self.connect()
            self.cursor.execute(sql, params or ())
            self.conn.commit()
            return self.cursor.rowcount
        except Exception as e:
            self.conn.rollback()
            raise e
        finally:
            self.disconnect()

    def fetchone(self, sql, params=None):
        try:
            self.connect()
            self.cursor.execute(sql, params or ())
            return self.cursor.fetchone()
        finally:
            self.disconnect()

    def fetchall(self, sql, params=None):
        try:
            self.connect()
            self.cursor.execute(sql, params or ())
            return self.cursor.fetchall()
        finally:
            self.disconnect()

    def lastrowid(self):
        return self.cursor.lastrowid


db = DB()
