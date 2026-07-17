import psycopg2
import logging
from src import config
from src.validate import load_raw, validate_data

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def get_connection():
    conn = psycopg2.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        dbname=config.DB_NAME,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
    )
    logging.info("Connected to Postgres")
    return conn


def create_table(conn):
    create_sql = """
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY,
        name TEXT,
        username TEXT,
        email TEXT,
        phone TEXT,
        website TEXT
    );
    """

    with conn.cursor() as cur:
        cur.execute(create_sql)
    conn.commit()
    logger.info("Ensured user table exists")


def insert_data(conn, df):
    insert_sql = """
    INSERT INTO users (id, name, username, email, phone, website)
    VALUES (%s, %s, %s, %s, %s, %s)
    ON CONFLICT (id) DO NOTHING;
    """
    with conn.cursor() as cur:
        for _, row in df.iterrows():
            cur.execute(insert_sql, (
                row["id"], row["name"], row["username"],
                row["email"], row["phone"], row["website"],
            ))
    conn.commit()
    logger.info(f"Inserted {len(df)} rows (duplicates skipped)")


if __name__ == "__main__":
    df = load_raw("users_raw.json")
    df = validate_data(df)

    conn = get_connection()
    create_table(conn)
    insert_data(conn, df)
    conn.close()
