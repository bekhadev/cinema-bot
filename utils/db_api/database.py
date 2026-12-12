import re
from typing import Optional, Union, Any, AsyncGenerator, List, Dict, Tuple
from asyncio import get_event_loop

import asyncpg
from contextlib import suppress


class PostgreSQLStorage:
    def __init__(self, database: str, host: str = 'localhost', port: int = 5432, user: str = 'postgres',
                 password: Optional[str] = None, create_pool: bool = True):
        """
        Initialize database
        :param database: Database name
        :param host: Database host
        :param port: Database port
        :param user: Database user
        :param password: Database password
        :param create_pool: Set True if you want to obtain a pool immediately
        """

        self.pool: Optional[asyncpg.pool.Pool] = None
        self.host: str = host
        self.port: int = port
        self.user: str = user
        self.password: str = password
        self.database = database

        if create_pool:
            loop = get_event_loop()
            loop.run_until_complete(self.acquire_pool())
        super().__init__()

    def __del__(self):
        if self.pool:
            self.pool.close()

    async def acquire_pool(self):
        """
        Creates a new PostgreSQL pool
        """
        if isinstance(self.pool, asyncpg.pool.Pool):
            with suppress(Exception):
                await self.pool.close()

        self.pool = await asyncpg.create_pool(host=self.host, port=self.port, user=self.user,
                                              password=self.password, database=self.database)

    @staticmethod
    def _verify_args(args: Optional[Union[Tuple[Union[Any, Dict[str, Any]], ...], Any]]):
        if args is None:
            args = tuple()
        if not isinstance(args, (tuple, dict)):
            args = (args,)
        return args

    async def apply(self, query: str, args: Optional[Union[Tuple[Any, ...], Dict[str, Any], Any]] = None) -> int:
        """
        Executes SQL query and returns the number of affected rows
        :param query: SQL query to execute
        :param args: Arguments passed to the SQL query
        :return: Number of affected rows
        """
        args = self._verify_args(args)
        async with self.pool.acquire() as conn:
            async with conn.transaction():
                try:
                    result = await conn.execute(query, *args)
                    return result
                except asyncpg.PostgresError as e:
                    return False

    async def select(self, query: str, args: Optional[Union[Tuple[Any, ...], Dict[str, Any], Any]] = None) -> \
            AsyncGenerator[Dict[str, Any], None]:
        """
        Generator that yields rows
        :param query: SQL query to execute
        :param args: Arguments passed to the SQL query
        :return: Yields rows one by one
        """
        args = self._verify_args(args)
        async with self.pool.acquire() as conn:
            async with conn.transaction():
                try:
                    async for record in conn.cursor(query, *args):
                        yield dict(record)
                except asyncpg.PostgresError:
                    pass

    async def get(self, query: str, args: Optional[Union[Tuple[Any, ...], Dict[str, Any], Any]] = None,
                  fetch_all: bool = False) -> Union[bool, List[Dict[str, Any]], Dict[str, Any]]:
        """
        Get a single row or a list of rows from the database
        :param query: SQL query to execute
        :param args: Arguments passed to the SQL query
        :param fetch_all: Set True if you need a list of rows instead of just a single row
        :return: A row or a list or rows
        """
        args = self._verify_args(args)
        async with self.pool.acquire() as conn:
            async with conn.transaction():
                try:
                    if fetch_all:
                        result = await conn.fetch(query, *args)
                        return [dict(record) for record in result]
                    else:
                        result = await conn.fetchrow(query, *args)
                        return dict(result) if result else {}
                except asyncpg.PostgresError:
                    return False

    async def check(self, query: str, args: Optional[Union[Tuple[Any, ...], Dict[str, Any], Any]] = None) -> int:
        args = self._verify_args(args)
        async with self.pool.acquire() as conn:
            async with conn.transaction():
                try:
                    result = await conn.execute(query, *args)
                    return int(result.split()[1])  # Returns the number of affected rows
                except asyncpg.PostgresError:
                    return 0

    async def get_random_movies(self, count=30):
        sql = """SELECT * FROM movies ORDER BY RANDOM() LIMIT $1"""
        params = (count,)
        return await self.get(sql, params, fetch_all=True)

    async def update_user(self, user_id, status='passive', table='users'):
        sql = f"""UPDATE {table} SET status=$1 WHERE user_id=$2"""
        return await self.apply(sql, (status, user_id))

    async def check_user_exists(self, user_id: int) -> bool:
        result = await self.get("""SELECT * FROM users WHERE user_id = $1""", (user_id,))
        if result:
            return result
        else:
            return False

    async def new_user(self, user_id: int):
        await self.apply("""INSERT INTO users (user_id, status) VALUES ($1, 'active')""", (user_id,))

    async def check_group_exists(self, group_id) -> bool:
        return bool(await self.check("""SELECT id FROM groups WHERE user_id = $1""", (group_id,)))

    async def new_group(self, group_id):
        await self.apply("""INSERT INTO groups (user_id, status) VALUES ($1, 'active')""", (group_id,))

    async def get_all_signals(self) -> bool:
        result = await self.get("""SELECT * FROM ads""")
        if result:
            return result
        else:
            return False

    async def all_user_count(self):
        all_res = await self.get("""SELECT COUNT(id) FROM users""")
        res = {}
        if all_res:
            res['all'] = all_res['count']
        active = await self.get("""SELECT COUNT(id) FROM users WHERE status = 'active'""")
        if active:
            res['active'] = active['count']
        passive = await self.get("""SELECT COUNT(id) FROM users WHERE status = 'passive'""")
        if passive:
            res['passive'] = passive['count']
        return res

    async def all_group_count(self):
        all_res = await self.get("""SELECT COUNT(id) FROM groups""")
        res = {}
        if all_res:
            res['all'] = all_res['count']
        active = await self.get("""SELECT COUNT(id) FROM groups WHERE status = 'active'""")
        if active:
            res['active'] = active['count']
        passive = await self.get("""SELECT COUNT(id) FROM groups WHERE status = 'passive'""")
        if passive:
            res['passive'] = passive['count']
        return res

    async def all_kino_count(self):
        all_res = await self.get("""SELECT COUNT(id) FROM movies""")
        return all_res

    async def all_views_count(self):
        sql = """SELECT views FROM movies"""
        return await self.get(sql, fetch_all=True)

    async def get_settings(self, name):
        sql = """SELECT * FROM settings WHERE name=$1"""
        return await self.get(sql, (name,))

    async def update_settings(self, name, value):
        sql = """UPDATE settings SET value=$1 WHERE name=$2"""
        return await self.apply(sql, (value, name))

    async def get_all_channels(self):
        sql = """SELECT * FROM channels"""
        return await self.get(sql, fetch_all=True)

    async def add_channel(self, channel_id):
        sql = """INSERT INTO channels (channel_id) VALUES ($1)"""
        return await self.apply(sql, (channel_id,))

    async def delete_channel(self, channel_id):
        sql = """DELETE FROM channels WHERE channel_id=$1"""
        return await self.apply(sql, (channel_id,))

    async def get_all_movies(self):
        sql = """SELECT * FROM movies"""
        return await self.get(sql, fetch_all=True)

    async def get_movies(self, code: int):
        return await self.get("""SELECT * FROM movies WHERE id = $1""", (code,))

    async def get_movies2(self, code: int):
        return await self.get("""SELECT * FROM movies WHERE id = $1""", (code,), fetch_all=True)

    async def new_saved_user(self, user_id: str, kino_id: str):
        await self.apply("""INSERT INTO saved (user_id, kino_id) VALUES ($1, $2)""", (user_id, kino_id))



    async def delete_saved(self,  user_id: str, kino_id:str):
        sql = """DELETE FROM `saved` WHERE `user_id`=%s AND `kino_id`=%s"""
        return await self.apply(sql, (user_id, kino_id))



    async def new_ads(self, text: str, url:str):
        await self.apply("""INSERT INTO `ads` (`text`, `url`) VALUES (%s, %s)""", (text, url))


    async def get_all_ads(self):
        sql = """SELECT * FROM `ads`"""
        return await self.get(sql, fetch_all=True)

    async def get_all_admins(self):
        sql = """SELECT * FROM `admins`"""
        return await self.get(sql, fetch_all=True)
    async def delete_ads(self,  url):
        sql = """DELETE FROM `ads` WHERE `id`=%s"""
        return await self.apply(sql, url)


    async def delete_admins(self,  url):
        sql = """DELETE FROM `admins` WHERE `id`=%s"""
        return await self.apply(sql, url)

    async def delete_saved(self, user_id: str, kino_id: str):
        sql = """DELETE FROM saved WHERE user_id=$1 AND kino_id=$2"""
        return await self.apply(sql, (user_id, kino_id))

    async def new_ads(self, text: str, url: str):
        await self.apply("""INSERT INTO ads (text, url) VALUES ($1, $2)""", (text, url))

    async def get_all_ads(self):
        sql = """SELECT * FROM ads"""
        return await self.get(sql, fetch_all=True)

    async def get_all_admins(self):
        sql = """SELECT * FROM admins"""
        return await self.get(sql, fetch_all=True)

    async def delete_ads(self, ad_id: int):
        sql = """DELETE FROM ads WHERE id=$1"""
        return await self.apply(sql, (ad_id,))

    async def delete_admins(self, admin_id: int):
        sql = """DELETE FROM admins WHERE id=$1"""
        return await self.apply(sql, (admin_id,))

