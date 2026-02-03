# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
#from collections.abc import Mapping
#from dataclasses import dataclass
#from typing import NamedTuple
#import datetime

# package imports
from pyweight.database.process.db_query import ReportQuery
#from pyweight.utils.sqlwrap.utils import query_table
from pyweight.wcm.process.item.utils import ItemToolBasic


class ItemUnitReport(ItemToolBasic):
    __slots__ = ['_url', 'number', 'name']
    
    def __init__(self, number:int, url: str):
        """
        """
        super().__init__(url=url)
        self.number = number
    #
    # -----------------------------------
    #
    def _pull_item(self, item:str = '*'):
        """ """
        table = (f"SELECT {item} FROM Item \
                  WHERE number = {self.number};")
        # [number, name, discipline, docs, time, description]
        rows = self.pull(table)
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
    # -----------------------------------
    #
    @property
    def df(self):
        """ """
        df = self._get_df()
        return df.to_native()
    #
    def _get_df(self):
        """ """
        data = self._pull_item()
        #
        mass = self.mass
        equipment = self.equipment
        #zone =  self.assembly
        data_df = []
        for key, item in mass.items():
            data_df.append([data[0], data[1],
                            #zone.asset, zone.component, zone.name,
                            #self.component.name, self.assembly.name,
                            item.mass_type, item.unit, item.quantity,
                            item.net, item.net_allowance, item.gross,
                            *item.CoG[1:4], #'global',
                            equipment.shape.type,  #*data.coordinate[1:5],
                            equipment.shape.footprint.name])
        #
        1 / 0
        cols = ['number', 'name',
                #'asset', 'component', 'assembly',
                'mass_type', 'unit', 'quantity', 'net', 'net_allowance', 'gross',
                'cog_x',  'cog_y', 'cog_z',  #'cog_system',
                'shape',
                #'coord_x', 'coord_y', 'coord_z', 'coord_system',
                'footprint', ]
                #'originator', 'timestamp']
        return  self.db.DataFrame(data_df, columns=cols)
    #
    # -----------------------------------
    #
#
#
class ItemCurrentUnitReport(ReportQuery):
    __slots__ = ['_url', 'db', 'builder',
                 '_item_number']

    def __init__(self, number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._item_number = number
    #
    # -----------------------------------
    #
    def _pull_item(self, item:str = '*'):
        """ """
        table = (f"SELECT {item} FROM Item \
                  WHERE number = {self._item_number};")
        # [number, name, discipline, docs, time, description]
        rows = self.pull(table)
        return rows
    #    
    # ---------------------------------
    #
    def _pull_df(self):
        """ """
        query2 = self._query_item()
        query2['where'].extend([f'Item.number = {self._item_number}'])
        query2['and_where'].extend(["ItemStatus.installed = 1"])
        #query2['order'].extend(["Item.number"])
        table2 = self.builder.table(query2)
        data = self.pull(table2, fetchall=True)        
        #
        cols = ['item_number', 'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance',
                'weight_code_factor', 'gross',
                'cog_x', 'cog_y', 'cog_z', 'project_name']
        dfnew = self.db.DataFrame(data, columns=cols)
        return dfnew        
    #
    # ---------------------------------
    #
#
# -----------------------------------
#
class ItemZoneResult(ReportQuery):
    __slots__ = ['_url', 'db', 'builder', 
                 '_assembly_number']

    def __init__(self, assembly_number: int,
                 #component_number: int, 
                 url: str,
                 installed: bool):
        """
        """
        super().__init__(url=url)
        self._installed = installed
        self._assembly_number = assembly_number
    #
    # -----------------------------------
    #
    #def _pull_local(self, item: str = '*') -> list | tuple:
    #    """
    #    """
    #    1 / 0
    #    table = f"SELECT Item.{item} \
    #              FROM Item \
    #              INNER JOIN ItemStatus on Item.number = ItemStatus.item_number\
    #            WHERE Item.assembly_number ={self._assembly_number}\
    #            AND ItemStatus.flag_installed = 1;"
    #    rows = self.pull(table, fetchall=True)
    #    return rows
    #
    # ---------------------------------
    #
    def _pull_df(self):
        """ """
        1 / 0
        query2 = self._query_assembly()
        query2['where'].extend([f'AssetAssembly.number = {self._assembly_number}'])
        query2['order'].extend(["Item.number"])
        table2 = self.builder.table(query2)
        data = self.pull(table2, fetchall=True)         
        #
        if self._installed:
            1 / 0
            query2['and_where'].extend(["ItemStatus.installed = 1"])
        
        cols = ['assembly_number', 'assembly_name',
                'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance', 'gross',
                'cog_x', 'cog_y', 'cog_z', 'project_name']
        dfnew = self.db.DataFrame(data, columns=cols)
        return dfnew        
    #
    # ---------------------------------
    #
    #
    # ---------------------------------
    #
 #
 #
class ItemCurrentZoneResult(ReportQuery):
    __slots__ = ['_url', 'db', 'builder',
                 '_assembly_number']

    def __init__(self, assembly_number: int,
                 # component_number: int,
                 url: str):
        """
        """
        super().__init__(url=url)
        #self._component_number = component_number
        self._assembly_number = assembly_number
    #
    # ---------------------------------
    #
    def _pull_df(self):
        """ """
        query2 = self._query_assembly()
        query2['where'].extend([f'AssetAssembly.number = {self._assembly_number}'])
        query2['and_where'].extend(["ItemStatus.installed = 1"])
        query2['order'].extend(["Item.number"])
        table2 = self.builder.table(query2)
        data = self.pull(table2, fetchall=True)         
        #
        cols = ['assembly_number', 'assembly_name',
                'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance', 'gross',
                'cog_x', 'cog_y', 'cog_z', 'project_name']
        dfnew = self.db.DataFrame(data, columns=cols)
        return dfnew        
    #
    # ---------------------------------
    #
 #