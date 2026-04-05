import sqlite3
from sqlite3 import Error

DB_FILE = "lms.db"

def create_connection():
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE)
        return conn
    except Error as e:
        print(e)
    return conn

def create_table(conn):
    try:
        sql_create_courses_table = """ CREATE TABLE IF NOT EXISTS courses (
                                        id integer PRIMARY KEY AUTOINCREMENT,
                                        topic text NOT NULL,
                                        target_audience text NOT NULL,
                                        generated_content text NOT NULL
                                    ); """
                                    
        sql_create_users_table = """ CREATE TABLE IF NOT EXISTS users (
                                        id integer PRIMARY KEY AUTOINCREMENT,
                                        username text NOT NULL UNIQUE,
                                        password text NOT NULL
                                    ); """
                                    
        c = conn.cursor()
        c.execute(sql_create_courses_table)
        c.execute(sql_create_users_table)
        
        # Varsayılan admin kullanıcısını ekle (eğer yoksa)
        c.execute("SELECT * FROM users WHERE username='admin'")
        if not c.fetchone():
            c.execute("INSERT INTO users (username, password) VALUES ('admin', '123456')")
            conn.commit()
            
    except Error as e:
        print(e)

def insert_course(conn, course):
    sql = ''' INSERT INTO courses(topic,target_audience,generated_content)
              VALUES(?,?,?) '''
    cur = conn.cursor()
    cur.execute(sql, course)
    conn.commit()
    return cur.lastrowid

def get_all_courses(conn):
    cur = conn.cursor()
    cur.execute("SELECT * FROM courses")
    rows = cur.fetchall()
    return rows

def verify_user(conn, username, password):
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    user = cur.fetchone()
    return user is not None

def add_user(conn, username, password):
    try:
        sql = ''' INSERT INTO users(username, password) VALUES(?,?) '''
        cur = conn.cursor()
        cur.execute(sql, (username, password))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False # Kullanıcı adı zaten var

if __name__ == '__main__':
    # Dosya doğrudan çalıştırılırsa tabloyu kur.
    conn = create_connection()
    if conn is not None:
        create_table(conn)
        conn.close()
