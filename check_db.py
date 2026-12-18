
from sqlalchemy import text
from app.db.database import engine

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        value = result.scalar_one()

        print("Database connected successfully!")
        print("Query result:", value)

except Exception as e:
    print("Database connection failed:", e)

finally:
    engine.dispose()
