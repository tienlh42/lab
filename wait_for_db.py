import os
import time

import psycopg2


def wait_for_db():
    db_params = {
        "dbname": os.getenv("POSTGRES_DB", "app_db"),
        "user": os.getenv("POSTGRES_USER", "app_user"),
        "password": os.getenv("POSTGRES_PASSWORD", "app_password"),
        "host": os.getenv("POSTGRES_HOST", "db"),
        "port": os.getenv("POSTGRES_PORT", "5432"),
    }

    for attempt in range(1, 31):
        try:
            conn = psycopg2.connect(**db_params)
            conn.close()
            print("PostgreSQL is ready.")
            return
        except psycopg2.OperationalError as exc:
            print(f"Attempt {attempt}/30: PostgreSQL not ready: {exc}")
            time.sleep(2)

    raise RuntimeError("PostgreSQL did not become ready in time.")


if __name__ == "__main__":
    wait_for_db()
