# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
#from collections.abc import Mapping
#from dataclasses import dataclass
#from typing import NamedTuple
#import datetime

# package imports
from pyweight.utils.sqlwrap.builder.sql_query_builder import SQLQueryBuilder

#
# -----------------------------------
#
class Builder:
    """ """
    __slots__ = ['_url', 'db', '_builder']
    def __init__(self, url:str):
        """ """
        self._url = url
    #
    def table(self, query:dict) -> str:
        """ """
        builder = SQLQueryBuilder()
        for key, value in query.items():
            #print(f"--> {key}")
            match key:
                case "select":
                    if len(value[0]) == 1:
                        builder.select("".join(value))
                    else:
                        builder.select(", ".join(value))
                case "case":
                    if not value: continue
                    sep = [", "] * len(value)
                    sep[-1] = " "
                    for idx, item in enumerate(value):
                        if not (name := item[2]):
                            name = ""
                        builder.case(columns=item[0],
                                     condition=item[1],
                                     name= name + sep[idx])
                case "from":
                    builder.from_table("".join(value))
                case "inner":
                    if not value: continue
                    for item in value:
                        builder.inner_join(item[0], item[1])
                case "where":
                    if not value: continue
                    builder.where("".join(value))
                case "and_where":
                    if not value:
                        continue
                    for item in value:
                        builder.and_where(item)
                case "group_by":
                    if not value: continue
                    print(f"{value}")
                    1 / 0
                case "having":
                    if not value: continue
                    print(f"{value}")                
                case "order":
                    if not value:
                        continue
                    elif len(value) == 1:
                        builder.order_by("".join(value))
                    else:
                        builder.order_by(", ".join(value))
                case "limit":
                    if not value: continue
                    print(f"{value}")
        #
        #print(builder.build())
        return builder.build()
#
# -----------------------------------
#
def query_table(select_query:dict,
                from_query:str,
                inner_query:str|None =None,
                where_query:str|None =None,
                and_query:str|None =None,
                order:str|None =None,
                groupby:str|None =None):
    """ """
    table = query_select(select_query)
    #table += ', '
    table += query_from(from_query, inner_query)
    #
    if where_query:
        table += ' WHERE ' + where_query
        #
        if and_query:
            table += ' AND ' + and_query
    #
    if groupby:
        table += f' GROUP BY {groupby}'
    #
    if order:
        table += f' ORDER BY {order}'
    #
    table += ';'
    return table
#
def query_select(query:dict):
    """ """
    table = f"Item.name, ItemMass.mass_type,\
              Mass.unit, Mass.quantity,\
              Mass.net, Mass.net_allowance,\
              Mass.net * (1 + Mass.net_allowance) AS gross,\
                 CASE\
                     WHEN Mass.datum_number IS NULL\
                         THEN CoG.x \
                         ELSE CoG.x + Coordinate.x \
                     END AS cog_x,\
                 CASE\
                     WHEN Mass.datum_number IS NULL\
                         THEN CoG.y \
                         ELSE CoG.y + Coordinate.y \
                     END AS cog_y,\
                 CASE\
                     WHEN Mass.datum_number IS NULL\
                         THEN CoG.z \
                         ELSE CoG.z + Coordinate.z \
                     END AS cog_z"
    if query['header']:
        table = f"{query['header']}, {table}"
    table = f"SELECT {table}"
    #
    if query['case']:
        table += f", {query['case']}"
    return table
#
def query_from(header:str, inner:str|None =None):
    """ """
    table = f" FROM {header}\
                {inner}\
                INNER JOIN ItemMass on ItemMass.item_number = item.number\
                INNER JOIN Mass on Mass.number = ItemMass.mass_number\
                INNER JOIN CoG on CoG.number = Mass.cog_number\
                INNER JOIN Coordinate on Coordinate.number = Mass.datum_number\
            "
    return table
#
#
# -----------------------------------
#