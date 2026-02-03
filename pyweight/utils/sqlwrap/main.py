# Copyright (c) 2020 dfwrap

#import datetime
from __future__ import annotations
from collections.abc import Mapping
import os
#import asyncio

# package imports
from pyweight.utils.dfwrap.main import DBframework
#from pyweight.utils.sqlwrap.builder.sql_query_builder import SQLQueryBuilder
from pyweight.utils.sqlwrap.utils import Builder

from sqlalchemy import create_engine, text


#from tortoise import Tortoise , run_async , connections
#from tortoise.transactions import in_transaction
#async def _init(url:str,):
#    await Tortoise.init(db_url=url,
#                        modules={"models": ["__main__"]})
#    await Tortoise.generate_schemas()
#
#async def _tortoise(url:str, table: str,
#                    params: list | tuple | None):
#    """ """
#    #async def connect(table, params):
#        #await Tortoise.init(db_url=url,
#        #                    modules={"models": ["__main__"]})
#        #await Tortoise.generate_schemas()
#        #
#    await _init(url)
#        #
#        # Need to get a connection. Unless explicitly specified,
#        # the name should be 'default'
#    #conn = Tortoise.get_connection("default")
#    conn = connections.get("default")
#        #
#    if params:
#            # You can also you parameters, but you need to use the right
#            # param strings for each dialect
#        rows = await conn.execute_query_dict(table, params)
#    else:
#            # Now we can execute queries in the normal autocommit mode
#        #async with in_transaction("default") as tconn:
#        rows = await conn.execute_query_dict(table)
#        #
#    #connections.close_all(discard=True)
#    #print(rows)
#    return rows
#    #return run_async(connect(table, params))
#
#async def _push_tortoise(model):
#    """ """
#    async def _push(model):
#        last_row = await model.all().order_by('-number').last()
#        return last_row.id
#
#    return run_async(_push(model))
#
#
#
class SQL_basic:
    #__slots__ = ['_url', 'db']

    def __init__(self, url:str):
        self._url = url
        self.builder = Builder(url=url)
        self.db = DBframework()
    #
    # ---------------------------------
    #
    def _alchemy(self, table: str,
                 params: dict | tuple | None):
        """ """
        table = text(table)
        engine = create_engine(self._url)

        with engine.connect() as conn:
            if params:
                rows = conn.execute(table, params)
            else:
                rows = conn.execute(table)
            conn.commit()
        return rows
    #
    #
    # ---------------------------------
    #
    def execute(self, table: str,
                params: dict | tuple | None = None):
        """ """
        #rows = run_async(_tortoise(self._url,
        #                 table, params))
        #print(rows)
        rows = self._alchemy(table, params)
        return rows

    def push(self, table: str,
             params: dict | tuple | None = None) -> int:
        """ """
        rows = self.execute(table, params)
        #try:
        return rows.lastrowid
        #except AttributeError:
            #async def _push(model):
            #    last_row = await model.all().order_by('-number').first()
            #    return last_row.id
            #return run_async(_push(rows))
            #row_id = _push_tortoise(rows)
            #if not rows:
            #    return 1
            #return len(rows)

    def pull(self, table: str,
             params: dict | tuple | None = None,
             fetchall: bool = False) -> tuple|None:
        """ """
        rows = self.execute(table, params)
        if fetchall:
            #try:
            items = rows.fetchall()
            #except AttributeError:
            #    items = rows.all()
        else:
            items = rows.fetchone()
        return items
    #
    # -----------------------------------
    #
    def _push_data(self, table: str,
                   cols: list[str], values: list) -> int:
        """"""
        query = dict(zip(cols, values))
        values = ', :'.join(cols)
        table = f"INSERT INTO {table} (" + ", ".join(cols)
        table += ") VALUES (:" + values + ");"
        lastrowid = self.push(table, query)
        return lastrowid
    #
    # -----------------------------------
    #
    def _pull_data(self, query:str,
                   item:str|None=None,
                   number:int|None=None,
                   column:str="*",
                   timestamp:bool=True,
                   fetchall: bool = False):
        """"""
        table = f"SELECT {column} FROM {query} "
        #
        if item:
            table += f"Where {item} = '{number}' "
        elif number:
            table += f"Where number = {number} "
        else:
            fetchall = True
        #
        if timestamp:
            table += f"ORDER BY timestamp DESC LIMIT 1 "
        table += ";"
        #
        rows = self.pull(table, fetchall=fetchall)
        return rows
    #
    # -----------------------------------
    #
    def __str__(self) -> str:
        """ """
        df = self.df
        table = self.db.tabulate(df)
        return table
    #
    # ---------------------------------
    #
    @property
    def df(self):
        """ """
        df = self._get_df()
        return df.to_native()

    #@df.setter
    #def df(self, df):
    #    """ """
    #    1/0
#
#
class SQLdb(SQL_basic):
    """SQL wrapper"""
    __slots__ = ['_url', '_db_name', 'db', 'builder',
                 '_system']

    def __init__(self, db_file: str|None=None,
                 url: str|None=None):
        """
        """
        self._system = 'wos'
        psystem = os.name
        if psystem == 'posix':
            self._system = 'posix'
        #else:
        #    self._system = 'wos'
        #
        url = self.get_url(db_file, url)
        super().__init__(url)
    #
    # -----------------------------------
    #
    def get_url(self, db_file: str|None, url: str|None):
        """ """
        if url:
            engine = create_engine(url)
        elif db_file:
            url = self._sqlite_url(db_file)
        else:
            raise IOError('input data missing')
        #self._url = url
        self._db_name = db_file
        return url

    def _sqlite_url(self, db_name:str):
        """ """
        file_name = db_name + '.db'
        path = os.path.abspath(file_name)
        try:
            os.remove(path)
        except FileNotFoundError:
            pass

        prefix = 'sqlite:///'
        #if self._system == 'posix':
        #    prefix = 'sqlite:////'
        #
        path = prefix + path
        return path
#
#
class GeneralSQL(SQL_basic, Mapping):
    #__slots__ = ['_url', '_db_name', 'db', 'builder']
    
    def __init__(self, url: str):
        """
        """
        super().__init__(url)
    #
    # ---------------------------------
    #
    @property
    def _labels(self):
        """
        """
        rows = self._pull_local(item='name')
        rows = [item[0] for item in rows]
        return rows
    #
    @property
    def _items(self):
        """ """
        rows = self._pull_local(item='number')
        rows = [item[0] for item in rows]
        return rows 
    #
    #
    # ---------------------------------
    #
    #def __setitem__(self, name: int|str,
    #                values: tuple|list|dict|int|str) -> None:
    #    """
    #    """
    #    try:
    #        idx = self._labels.index(name)
    #        raise f"Item {name} already exist"
    #    except ValueError:
    #        self._labels.append(name)
    #        self._items.append(values)
    #
    def __getitem__(self, name: int|str) -> tuple:
        """
        """
        try:
            idx = self._labels.index(name)
            return self._items[idx]
        except ValueError:
            raise IndexError(f' Item: {name} not valid')    
    #
    # ---------------------------------
    #
    def __len__(self) -> int:
        return len(self._labels)

    def __iter__(self):
        """
        """
        return iter(self._labels)

    def __contains__(self, value) -> bool:
        return value in self._labels
    #
    #def __str__(self) -> str:
    #    """ """
    #    df = self.df
    #    table = self.db.tabulate(df)
    #    return table
    #
    # ---------------------------------
    #
    #
    #@df.setter
    #def df(self, df):
    #    """ """
    #    1/0
    #
    # ---------------------------------
    #
#