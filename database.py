
import sqlite3
import json


DB_NAME = "history.db"


# DATABASE CONNECTION

def get_connection():
    return sqlite3.connect(DB_NAME)


# CREATE TABLES AND UPDATE OLD DATABASE

def create_table():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS search_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Add new columns without deleting old records

    cursor.execute("PRAGMA table_info(search_history)")
    columns = [column[1] for column in cursor.fetchall()]

    if "summary" not in columns:
        cursor.execute(
            "ALTER TABLE search_history ADD COLUMN summary TEXT DEFAULT ''"
        )

    if "messages" not in columns:
        cursor.execute(
            "ALTER TABLE search_history ADD COLUMN messages TEXT DEFAULT '[]'"
        )

    conn.commit()
    conn.close()


# SAVE NEW CONVERSATION

def save_search(topic, summary=""):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO search_history (topic, summary, messages)
        VALUES (?, ?, ?)
    """, (topic, summary, "[]"))

    conversation_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return conversation_id


# GET ALL HISTORY

def get_history():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, topic, searched_at
        FROM search_history
        ORDER BY id DESC
    """)

    history = cursor.fetchall()

    conn.close()

    return history


# GET ONE OLD CONVERSATION

def get_conversation(conversation_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, topic, summary, messages
        FROM search_history
        WHERE id = ?
    """, (conversation_id,))

    result = cursor.fetchone()

    conn.close()

    if result:

        return {
            "id": result[0],
            "topic": result[1],
            "summary": result[2] or "",
            "messages": json.loads(result[3] or "[]")
        }

    return None


# SAVE CHAT MESSAGES

def update_messages(conversation_id, messages):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE search_history
        SET messages = ?
        WHERE id = ?
    """, (json.dumps(messages), conversation_id))

    conn.commit()
    conn.close()


# CLEAR HISTORY

def clear_history():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM search_history")

    conn.commit()
    conn.close()

