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


class ProjectReport(ReportQuery):
    __slots__ = ['_url', 'db', 'builder']
    
    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
        #self._installed = installed
    #
    # -----------------------------------
    #
    def _pull_local(self, item:str = '*'):
        """ """
        table = f"SELECT Project.{item} FROM Project ;"
        return self.pull(table, fetchall=True)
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
    #
    def _pull_df(self):
        """
        ['number', 'name', 'organization', 'latitude', 'longitude',
        'timestamp', 'originator', 'description']
        """
        query2 = self._query_project()
        #
        query2['order'].extend(["AssetAssembly.number"])
        table2 = self.builder.table(query2)
        data = self.pull(table2, fetchall=True)
        #
        #if self._installed:
        #    query2 = self._query_project()
        #    query2['order'].extend(["AssetAssembly.number"])
        #    table2 = self.builder.table(query2)
        #    data = self.pull(table2, fetchall=True)
        #    1 / 0
        #
        groups = self._groups()
        data = [[*item[:-1], groups[item[-1]]] if item[-1]
                else [*item[:-1], '--']
                for item in data]
        #
        #cols = ['project_number', 'project_name',
        #        'group_name', 'group_level', 'asset_name',
        #        'component_name', 'assembly_name',
        #        'item_number', 'item_name', 'mass_type',
        #        'unit', 'quantity', 'net', 'net_allowance', 'gross',
        #        'cog_x', 'cog_y', 'cog_z', 'group_predecessor']
        #
        cols = ['project_number', 'project_name',
                'phase_factor','group_factor','project_factor',
                'group_name', 'group_level', 'asset_name',
                'component_name', 'assembly_name',
                'item_number', 'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance',
                'weight_code_factor', 'gross',
                'cog_x', 'cog_y', 'cog_z', 'group_predecessor']
        #
        dfnew = self.db.DataFrame(data, columns=cols)
        return dfnew        
    #
    # -----------------------------------
    #
#
#
#
class ProjectItemReport(ReportQuery):
    __slots__ = ['_url', 'db', 'builder', 
                 '_project_number'] 

    def __init__(self, number: int, url: str,
                 installed: bool):
        """
        """
        super().__init__(url=url)
        self._project_number = number
        self._installed = installed
    #
    #
    # -----------------------------------
    #
    @property
    def df(self):
        """ """
        df = self._get_df()
        return df.to_native()

    #
    #
    def _pull_df(self):
        """
        ['number', 'name', 'organization', 'latitude', 'longitude',
        'timestamp', 'originator', 'description']
        """
        query2 = self._query_project(active=False)
        #
        query2['where'].extend([f'Project.number = {self._project_number}'])
        query2['and_where'].extend(["WeightGroupItem.active = 1"])
        query2['order'].extend(["AssetAssembly.number"])
        table2 = self.builder.table(query2)
        data = self.pull(table2, fetchall=True)
        #
        if self._installed:
            query2 = self._query_project(active=False)
            #query2['inner'].extend([('ItemStatus', 'ItemStatus.item_number = item.number')])
            query2['where'].extend([f'Project.number IS NOT {self._project_number}'])
            query2['and_where'].extend(['WeightGroupItem.active = 1',
                                        'ItemStatus.project_number IS NOT NULL',
                                        'ItemStatus.installed = 1'])
            query2['order'].extend(["AssetAssembly.number"])
            table2 = self.builder.table(query2)
            data2 = self.pull(table2, fetchall=True)
            data.extend(data2)
        #
        groups = self._groups()
        data = [[*item[:-1], groups[item[-1]]] if item[-1]
                    else [*item[:-1], '--']
                    for item in data]
        #
        #cols = ['project_number', 'project_name',
        #        'group_name', 'group_level', 'asset_name',
        #        'component_name', 'assembly_name',
        #        'item_number', 'item_name', 'mass_type',
        #        'unit', 'quantity', 'net', 'net_allowance', 'gross',
        #        'cog_x', 'cog_y', 'cog_z', 'group_predecessor']
        #
        cols = ['project_number', 'project_name',
                        'phase_factor','group_factor','project_factor',
                        'group_name', 'group_level', 'asset_name',
                        'component_name', 'assembly_name',
                        'item_number', 'item_name', 'mass_type',
                        'unit', 'quantity', 'net', 'net_allowance',
                        'weight_code_factor', 'gross',
                        'cog_x', 'cog_y', 'cog_z', 'group_predecessor']
        #
        dfnew = self.db.DataFrame(data, columns=cols)
        return dfnew         

    #
    # -----------------------------------
    #
#
#
#