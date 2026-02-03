# Copyright (c) 2020 dfwrap

#
# Python stdlib imports
from __future__ import annotations
#
# package imports
import narwhals as nw
from narwhals.typing import DataFrameT, IntoSeries
#from narwhals.typing import IntoFrameT, IntoDataFrameT
import numpy as np
#
#
class DBframework:
    """Dataframe Wrapper """
    __slots__ = ['_df', '_db_name', '_native', 
                 '_DataFrame', '_Series']

    def __init__(self):
        """
        """
        # TODO: relocate it?
        self._from_native()
    #
    def _from_native(self):
        """ get native dfwrap in narwhals"""
        # FIXME : allow for more modules
        try:
            import polars as pl
            self._native = 'polars'
            self._DataFrame = pl.DataFrame
            self._Series = pl.Series            
        except ModuleNotFoundError:
            try:
                import pandas as pd
                self._native = 'pandas'
                self._DataFrame = pd.DataFrame
                self._Series = pd.Series                
            except ModuleNotFoundError:
                raise ModuleNotFoundError("install Pandas")
        #

    #
    #def __call__(self, data: list | dict,
    #             columns: None | list = None,
    #             index: None | list = None):
    #    """
    #    :param data:
    #    :param columns:
    #    :param index:
    #    """
    #    #if self._db_name:
    #    #    return self._df(data, columns, index,
    #    #                    db_name=self._db_name)
    #    #else:
    #    self._df = self._pd(data, columns=columns, index=index)
    #    return self._df
    #    #return self._pd(data, columns, index)
    #
    #
    #@property
    #def DataFrame(self) :
    #    """ return selected module dfwrap"""
    #    #df_nw = nw.from_native(self._df)
    #    return self._df.DataFrame
    #
    #@property
    def DataFrame(self, data:dict|list|tuple,
                  columns:list|tuple|np.ndarray|None=None
                  ) -> DataFrameT:
        """ return selected module dfwrap"""
        #return self._df.DataFrame
        #if isinstance(data, dict):
        #    df = self._DataFrame(data=data)
        if isinstance(data, (list,tuple, np.ndarray)):
            data = list(map(list, zip(*data)))
            if not columns:
                columns = [x for x in range(len(data))]
            data = {column:data[x] for x, column in enumerate(columns)}
            #df = self._DataFrame(data=data)
        #else:
        #    1/0
        #
        if self._native in ['polars']:
            df = self._DataFrame(data=data, strict=False)
        else:
            df = self._DataFrame(data=data)        
        #print('-->')
        return nw.from_native(df)
    #
    def Series(self, data: list,
               name: int|float|str|None=None,
               dtype=None) -> IntoSeries:
        """ """
        if self._native in ['polars']:
            df = self._Series(name=name, values=data,  dtype=dtype)
        else:
            df = self._Series(data, name=name, dtype=dtype)
        return nw.from_native(df, series_only=True)
    #
    # ------------------------------------
    #
    @property
    def nan(self):
        """ """
        return np.nan
    #
    #
    @property
    def dtypes(self):
        """ """
        return nw.dtypes
    #
    @property
    def concat(self):
        return nw.concat
    #
    @property
    def col(self):
        """ """
        return nw.col
    #
    #@property
    #def all(self):
    #    """ """
    #    return nw.all
    #
    @property
    def exclude(self):
        """ """
        return nw.exclude
    #
    @property
    def when(self):
        """ """
        return nw.when
    #
    @property
    def lit(self):
        """ """
        return nw.lit
    #
    @property
    def sum_horizontal(self):
        """ """
        return nw.sum_horizontal
    #
    @property
    def from_native(self):
        """ """
        return nw.from_native    
    #
    # ------------------------------------
    #
    #@property
    def read_sql_query(self, query: str, sql):
        """ """
        #cur = connection.cursor()
        #cur.execute(query)
        #record = cur.fetchall()
        results = sql.execute(query)
        rows = results.fetchall()
        cols = results.keys()
        #rows = sql.pull(query, fetchall=True)
        #cols = [description[0] for description in sql.description]
        return self.DataFrame(data=rows, columns=cols)
    #
    #
    def stack(self, df: DataFrameT, on: str|list):
        """ """
        #new = []
        #for key, item in df.group_by(on):
        #    new.append(item.select(self.exclude(on)).to_numpy())
        #
        new = [item.select(self.exclude(on)).to_numpy()
               for key, item in df.group_by(on)]
        return np.concatenate(new, axis=None)
    #
    def unstack(self, df: DataFrameT, vector, on: str|list):
        """ """
        # The columns that will be updated
        columns = [c for c in df.columns if c not in on]
        #df_zeros = df.with_columns(nw.exclude(on) * float(0.0))
        df_temp = df.select(columns)
        vector = vector.reshape(df_temp.shape)
        nodes = df.select(on).to_numpy().flatten()
        #nodes = nodes.flatten()
        df_new = self._DataFrame(data=vector, columns=columns)
        df_new = df_new.with_columns(self.Series(nodes).alias(on))
        #1 / 0
        return df_new.select(df.columns)
    #
    def update(self, df: DataFrameT, df_other,  join_columns:list[str],
               how: str = 'left', coalesce: bool=True) -> DataFrameT:
        """Updates dfwrap with the values in df_other after joining on the join_columns"""
        
        # The columns that will be updated
        columns = [c for c in df_other.columns if c not in join_columns]
        #col_temp = [f'{item}_NEW' for item in columns]
        df_temp = df.join(df_other, how=how, on=join_columns, suffix='_NEW')
        
        if how in ['full']:
            columns = df_other.columns
        
        if coalesce:
            for x, item in enumerate(columns):
                df_temp = df_temp.with_columns(nw.col(f'{item}_NEW').fill_null(nw.col(item))).drop(item).rename({f'{item}_NEW': item})
        
        #df_ans = (df.join(df_other, how='left', on=join_columns, suffix='_NEW')      
        #          .with_columns(**{
        #              c: nw.coalesce([nw.col(c+'_NEW'), nw.col(c)]) for c in columns # <-This updates the columns
        #              }).select(nw.all().exclude('^.*_NEW$') # <- this drops the temporary '*_NEW' columns
        #                        )
        #          )    
        return df_temp
    #
    def assign(self, df: DataFrameT, data: dict) -> DataFrameT:
        """ """
        rows, cols = df.shape # (rows, cols)
        new_data = {}
        if isinstance(data, dict):
            for key, item in data.items():
                if isinstance(item, (tuple, list, np.ndarray)):
                    if len(item) != rows:
                        raise IOError(f'rows {len(item)} != {rows}')
                    new_data[key] = self.Series(item)
                #elif isinstance(item, IntoSeries):
                #    1 / 0
                else:
                    new_data[key] = self.Series([item] * rows)
        else:
            raise IOError('data type not recognized')
        #
        return df.with_columns(**new_data)
    #
    def fill_null(self, df: DataFrameT,
                  columns:list|tuple|None = None):
        """ """
        if not columns:
            columns = df.columns
        
        for item in columns:
            #print(item)
            df = df.with_columns(nw.col(item).fill_null(float(0)))
        return df
    #
    # ------------------------------------
    #
    def to_sql(self, df:DataFrameT, table_name: str, sql,
               if_exists:str='fail')-> None|int: #, index:bool=False
        """ dfwrap to sqlwrap"""

        table = f"INSERT INTO {table_name} ("
        #if index:
        #    table += f" Indices, "

        header = df.columns
        values = [f':{item}' for item in header]
        table += ", ".join([item for item in header])
        table += ") VALUES( "
        table += ", ".join(values)
        #table += ")"
        #
        #if index:
        #    table += "?, "
        #table += ", ".join(["?" for item in header])
        table += ");"
        #
        data = [df.get_column(item).to_list() for item in header]
        data = list(map(list, zip(*data)))
        data =  tuple(dict(zip(header, item)) for item in data)
        #
        #cur = connection.cursor()
        #try:
        #    cur.executemany(table, data)
        #except sqlite3.Error as e:
        #    raise RuntimeError(e)
        #connection.commit()
        #
        sql.push(table, data)
        #1 / 0
    #
    #def to_dict(self, df:DataFrameT, as_series: bool = True):
    #    """ """
    #    #newdict = dict(df.iter_rows())
    #    for item in df.iter_rows(named=True):
    #        item
    #    1/0
    #
    #@property
    def ExcelWriter(self):
        """ """
        1 / 0
        return self._df.ExcelWriter
    #     
    #
    # ------------------------------------
    #    
    #
    #@df.setter
    #def df(self, data: list | dict,
    #       columns: None | list = None,
    #       index: None | list = None):
    #    """ """
    #    self._df = self.__call__(data, columns, index)
    #
    #
    def tabulate(self, df, headers=None, tablefmt: str = 'psql'):
        """
        df : The source dfwrap
        headers : To denote that the keys of the dfwrap needs to be used as table headrs
        tablefmt : To denote the dfwrap needs to be printed as psql format
        """
        df = nw.from_native(df)
        df_columns = df.columns
        #
        max_len_in_lst = lambda lst: len(sorted(lst, reverse=True, key=len)[0])
        align_center = lambda st, sz: "{0}{1}{0}".format(" " * (1 + (sz - len(st)) // 2), st)[:sz] if len(st) < sz else st
        align_right = lambda st, sz: "{0}{1} ".format(" " * (sz - len(st) - 1), st) if len(st) < sz else st
        max_col_len = max_len_in_lst(df_columns)
        #
        #max_val_len_for_col = dict([(col, max_len_in_lst(df.iloc[:, idx].astype('str')))
        #                            for idx, col in enumerate(df_columns)])

        #max_val_len_for_col = dict([(col, max_len_in_lst(df[:, idx].cast(nw.String)))
        #                            for idx, col in enumerate(df_columns)])
        #
        max_val_len_for_col = {}
        for idx, col in enumerate(df_columns):
            try:
                max_val_len_for_col[col] = max_len_in_lst(df[:, idx].cast(nw.String))
            except TypeError:
                max_val_len_for_col[col] = len(col)
        #
        #
        col_sizes = dict([(col, 2 + max(max_val_len_for_col.get(col, 0), max_col_len))
                          for col in df_columns])

        build_hline = lambda row: '+'.join(['-' * col_sizes[col]
                                            for col in row]).join(['+', '+'])
        build_data = lambda row, align: "|".join([align(str(val), col_sizes[df_columns[idx]])
                                                  for idx, val in enumerate(row)]).join(['|', '|'])
        hline = build_hline(df_columns)
        out = [hline, build_data(df_columns, align_center), hline]
        #
        #for _, row in df.iterrows():
        #    out.append(build_data(row.tolist(), align_right))
        for row in df.iter_rows():
            out.append(build_data(row, align_right))
        out.append(hline)
        return "\n".join(out)
    #
    # ------------------------------------
    #    
#
#
#
