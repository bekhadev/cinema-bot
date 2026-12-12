import asyncpg
import asyncio

DB_NAME = "kino"
DB_PASSWORD = "6262"
DB_USERNAME = "postgres"
DB_PORT = 5432
DB_SERVER = "localhost"

# Ma'lumotlar bazasiga ulanish uchun bog'lanishni o'rnatish
async def create_tables():
    conn = await asyncpg.connect(user=DB_USERNAME, password=DB_PASSWORD,
                                 database=DB_NAME, host=DB_SERVER, port=DB_PORT)

    create_mailing_table = """
    CREATE TABLE IF NOT EXISTS mailing (
      id SERIAL PRIMARY KEY,
      status VARCHAR(50) NOT NULL,
      chat_id BIGINT NOT NULL,
      message_id BIGINT NOT NULL,
      reply_markup TEXT NOT NULL,
      mail_type TEXT NOT NULL,
      offset BIGINT NOT NULL,
      send BIGINT NOT NULL,
      not_send BIGINT NOT NULL,
      type TEXT NOT NULL,
      location VARCHAR(50) NOT NULL
    )
    """

    create_users_table = """
    CREATE TABLE IF NOT EXISTS users (
        id SERIAL PRIMARY KEY,
        user_id VARCHAR(100) NOT NULL,
        status TEXT
    )
    """

    create_admins_table = """
    CREATE TABLE IF NOT EXISTS admins (
        id SERIAL PRIMARY KEY,
        user_id VARCHAR(100) NOT NULL,
        name TEXT
    )
    """

    create_groups_table = """
    CREATE TABLE IF NOT EXISTS groups (
      id BIGSERIAL PRIMARY KEY,
      user_id BIGINT NOT NULL,
      status VARCHAR(50) NOT NULL
    )
    """

    create_ads_table = """
    CREATE TABLE IF NOT EXISTS ads (
        id SERIAL PRIMARY KEY,
        text VARCHAR(500) NOT NULL,
        url TEXT
    )
    """

    create_channels_table = """
    CREATE TABLE IF NOT EXISTS channels (
      id BIGSERIAL PRIMARY KEY,
      channel_id VARCHAR(255) NOT NULL UNIQUE
    )
    """

    create_settings_table = """
    CREATE TABLE IF NOT EXISTS settings (
      id BIGSERIAL PRIMARY KEY,
      name VARCHAR(255) NOT NULL DEFAULT 'channels' UNIQUE,
      value VARCHAR(255) NOT NULL DEFAULT 'True'
    )
    """

    create_movie_table = """
    CREATE TABLE IF NOT EXISTS movies (
        id SERIAL PRIMARY KEY,
        name TEXT,
        quality TEXT,
        file_id TEXT,
        file_size TEXT,
        views TEXT
    )
    """

    create_saved_table = """
    CREATE TABLE IF NOT EXISTS saved (
        id SERIAL PRIMARY KEY,
        user_id TEXT,
        kino_id TEXT
    )
    """

    await conn.execute(create_mailing_table)
    await conn.execute(create_users_table)
    await conn.execute(create_admins_table)
    await conn.execute(create_groups_table)
    await conn.execute(create_ads_table)
    await conn.execute(create_channels_table)
    await conn.execute(create_settings_table)
    await conn.execute(create_movie_table)
    await conn.execute(create_saved_table)

    await conn.close()

# O'zgarishlarni saqlash va ulanishni yopish
loop = asyncio.get_event_loop()
loop.run_until_complete(create_tables())

print("Jadvallar muvaffaqiyatli yaratildi.")
