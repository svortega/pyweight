# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
#from collections import deque
#from collections.abc import Mapping
#from typing import NamedTuple
#import datetime

# package imports
from pyweight.database.process.db_query import ReportQuery

#
#
class AssetCurrentReport(ReportQuery):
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
        table = f"SELECT {item} FROM Asset; "
        return self.pull(table, fetchall=True)    
    #
    # -----------------------------------
    #
    def _pull_df(self):
        """
        ['number', 'name', 'organization', 'latitude', 'longitude',
        'timestamp', 'originator', 'description']
        """
        query2 = self._query_asset()
        #
        #query2['case'].extend([([('ItemStatus.installed = 1', 'Project.name')], 0, 'project_name')])
        #query2['inner'].extend([('Project', 'ItemStatus.project_number = Project.number')])
        query2['where'].extend(['ItemStatus.installed = 1'])
        #query2['order'].extendleft(["AssetAssembly.number"])
        #
        table2 = self.builder.table(query2)
        rows = self.pull(table2, fetchall=True)
        #
        cols = ['asset_number', 'asset_name',
                'component_name', 'assembly_name',
                'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance',
                'weight_code_factor', 'gross',
                'cog_x', 'cog_y', 'cog_z',
                'project_name', 'project_factor']
        dfnew = self.db.DataFrame(rows, columns=cols)
        return dfnew
    #
    # -----------------------------------
    #
#
#
class AssetCurrentItemReport(ReportQuery):
    __slots__ = ['_url',  'db', 'builder',
                 '_asset_number']

    def __init__(self, number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._asset_number = number
        #self._installed = installed
    #
    # -----------------------------------
    #
    def _get_data(self, item: str = '*'):
        """ """
        table = f"SELECT Asset.{item} \
                  FROM Asset\
                    WHERE Asset.number = {self._asset_number};"
        row = self.pull(table, fetchall=False)
        return row
    #
    # -----------------------------------
    #
    def _pull_df(self):
        """
        ['number', 'name', 'organization', 'latitude', 'longitude',
        'timestamp', 'originator', 'description']
        """
        query2 = self._query_asset()
        #
        #query2['case'].extend([([('ItemStatus.installed = 1', 'Project.name')], 0, 'project_name')])
        #query2['inner'].extend([('Project', 'ItemStatus.project_number = Project.number')])
        query2['where'].extend([f'Asset.number = {self._asset_number}'])
        #query2['and_where'].extend(["ItemStatus.installed = 1"])
        query2['order'].extend(["AssetComponent.number"])
        #
        table2 = self.builder.table(query2)
        rows = self.pull(table2, fetchall=True)
        #
        cols = ['asset_number', 'asset_name',
                'component_name', 'assembly_name',
                'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance',
                'weight_code_factor', 'gross',
                'cog_x', 'cog_y', 'cog_z',
                'project_name', 'project_factor']
        dfnew = self.db.DataFrame(rows, columns=cols)
        return dfnew
    #
    # -----------------------------------
    #
#
# -----------------------------------
#
class ComponentCurrentReport(ReportQuery):
    __slots__ = ['_url', 'db', 'builder',
                 '_asset_number']

    def __init__(self, asset_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._asset_number = asset_number
    #
    # ---------------------------------
    #
    def _pull_local(self, item :str = '*'):
        """ """
        table = f"SELECT {item} FROM AssetComponent\
                    WHERE asset_number = {self._asset_number} ;"
        return self.pull(table, fetchall=True)
    #
    # ---------------------------------
    #
    def _pull_df(self):
        """ """
        query2 = self._query_component()
        query2['case'].extend([([('ItemStatus.installed = 1', 'Project.name')], 0, 'project_name')])
        #query2['inner'].extend([('Project', 'ItemStatus.project_number = Project.number')])
        query2['where'].extend([f'AssetComponent.asset_number = {self._asset_number}'])
        query2['and_where'].extend(["ItemStatus.installed = 1"])
        query2['order'].extend(["AssetComponent.number"])
        #
        table2 = self.builder.table(query2)
        data = self.pull(table2, fetchall=True)        
        #
        cols = ['component_number', 'component_name',
                'assembly_name',
                'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance', 'gross',
                'cog_x', 'cog_y', 'cog_z', 'project_name']
        dfnew = self.db.DataFrame(data, columns=cols)        
        return dfnew
    #
    # ---------------------------------
    #
#
#
class ComponentCurrentItemReport(ReportQuery):
    __slots__ = ['_url', '_db_name', 'db', 'builder',
                 '_component_number']

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
    #
    # -----------------------------------
    #
    def _pull_asset(self, item :str ='*'):
        """ """
        table = f"SELECT Asset.{item} \
                    FROM Asset, AssetComponent\
                    WHERE AssetComponent.number = {self.number} \
                    AND AssetComponent.asset_number = Asset.number;"
        rows = self.pull(table, fetchall=False)
        return rows
    #
    # ---------------------------------
    #
    # ---------------------------------
    #
    def _pull_df(self):
        """ """
        query2 = self._query_component()
        #
        #query2['case'].extend([([('ItemStatus.installed = 1', 'Project.name')], 0, 'project_name')])
        query2['where'].extend([f'AssetComponent.number = {self._component_number}'])
        query2['and_where'].extend(["ItemStatus.installed = 1"])
        query2['order'].extend(["AssetAssembly.number"])
        #
        table2 = self.builder.table(query2)
        data = self.pull(table2, fetchall=True)        
        #
        cols = ['component_number', 'component_name',
                'assembly_name',
                'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance',
                'weight_code_factor','gross',
                'cog_x', 'cog_y', 'cog_z',
                'project_name', 'project_factor']
        #
        dfnew = self.db.DataFrame(data, columns=cols)
        return dfnew
    #
    # ---------------------------------
    #
#
class ComponentItemReportProject(ReportQuery):
    __slots__ = ['_url', '_db_name', 'db', 'builder',
                 '_component_number']

    def __init__(self, component_number: int,
                 asset_number: int,
                 project_number: int,
                 url: str, installed: bool):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
        self._project_number = project_number
        self._asset_number = asset_number
        self._installed = installed
    #
    # -----------------------------------
    #
    def _pull_asset(self, item :str ='*'):
        """ """
        1 / 0
        table = f"SELECT Asset.{item} \
                    FROM Asset, AssetComponent\
                    WHERE AssetComponent.number = {self.number} \
                    AND AssetComponent.asset_number = Asset.number;"
        rows = self.pull(table, fetchall=False)
        return rows
    #
    # ---------------------------------
    #
    # ---------------------------------
    #
    def _pull_df(self):
        """ """
        #
        query2 = self._query_project_asset(active=False)
        #
        query2['where'].extend([f'AssetAssembly.component_number = {self._component_number}'])
        query2['and_where'].extend([f'Asset.number = {self._asset_number}',
                                    f'Project.number = {self._project_number}',
                                    'WeightGroupItem.active = 1'])
        table2 = self.builder.table(query2)
        data = self.pull(table2, fetchall=True)
        #
        if self._installed:
            query2 = self._query_project_asset(active=False)
            #query2['inner'].extend([('ItemStatus', 'ItemStatus.item_number = item.number')])
            query2['where'].extend([f'AssetAssembly.component_number = {self._component_number}'])
            query2['and_where'].extend([f'Asset.number = {self._asset_number}',
                                        'WeightGroupItem.active = 1',
                                        f'Project.number IS NOT {self._project_number}',
                                        'ItemStatus.project_number IS NOT NULL',
                                        'ItemStatus.installed = 1'])
            #query2['not_where'].extend([f'Project.number = {self._project_number}'])
            table2 = self.builder.table(query2)
            data2 = self.pull(table2, fetchall=True)
            data.extend(data2)
        #
        groups = self._groups()
        data = [[*item[:-1], groups[item[-1]]] if item[-1]
                else [*item[:-1], '--']
                for item in data]
        #
        cols = ['project_number', 'project_name',
                'phase_factor','group_factor','project_factor',
                'group_name', 'group_level', 'asset_name',
                'component_name', 'assembly_name',
                'item_number', 'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance',
                'weight_code_factor', 'gross',
                'cog_x', 'cog_y', 'cog_z', 'group_predecessor']          
        dfnew = self.db.DataFrame(data, columns=cols)
        return dfnew
    #
    # ---------------------------------
    #
#
# -----------------------------------
#
class ZoneCurrentReport(ReportQuery):
    __slots__ = ['_url', '_db_name', 'db', 'builder',
                 '_component_number']

    def __init__(self,
                 component_number: int,
                 url: str, installed: bool):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
        self._installed = installed
    #
    # -----------------------------------
    #
    def _pull_item(self, item: str = '*'):
        """
        [number, name, facility, item description]
        """
        table = f"SELECT {item} FROM AssetAssembly \
                WHERE component_number = {self._component_number} ;"
        #
        rows = self.pull(table, fetchall=True)
        return rows
    #
    # ---------------------------------
    #
    def _pull_df(self):
        """ """
        query2 = self._query_assembly()
        query2['where'].extend([f'AssetAssembly.component_number = {self._component_number}'])
        query2['and_where'].extend(["ItemStatus.installed = 1"])        
        table2 = self.builder.table(query2)
        data = self.pull(table2, fetchall=True)
        #
        if self._installed:
            1 / 0        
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
# -----------------------------------
#
class ZoneProjectItemReport(ReportQuery):
    __slots__ = ['_url', '_db_name', 'db', 'builder',
                 '_zone_number','_component_number',
                 'zone', '_weight', '_item']

    def __init__(self, assembly_number: int,
                 component_number: int,
                 project_number: int,
                 url: str, installed: bool):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
        self._zone_number = assembly_number
        self._project_number = project_number
        self._installed = installed
    #
    # ---------------------------------
    #
    def _pull_df(self):
        """ """
        # Project's item data
        query2 = self._query_project_asset(active=False)
        #
        query2['where'].extend([f'AssetAssembly.component_number = {self._component_number}'])
        query2['and_where'].extend([f'AssetAssembly.number = {self._zone_number}',
                                    f'Project.number = {self._project_number}',
                                    'WeightGroupItem.active = 1'])
        table2 = self.builder.table(query2)
        data = self.pull(table2, fetchall=True)
        # installed items data
        if self._installed:
            query2 = self._query_project_asset(active=False)
            #query2 = self._query_assembly()
            #query2['inner'].extend([('ItemStatus', 'ItemStatus.item_number = item.number')])
            query2['where'].extend([f'AssetAssembly.component_number = {self._component_number}'])
            query2['and_where'].extend([f'AssetAssembly.number = {self._zone_number}',
                                        'WeightGroupItem.active = 1',
                                        f'Project.number IS NOT {self._project_number}', 
                                        'ItemStatus.project_number IS NOT NULL', 
                                        'ItemStatus.installed = 1'])
            #query2['not_where'].extend([f'Project.number = {self._project_number}'])
            table2 = self.builder.table(query2)
            data2 = self.pull(table2, fetchall=True)
            data.extend(data2)
        #
        groups = self._groups()
        data = [[*item[:-1], groups[item[-1]]] if item[-1]
                else [*item[:-1], '--']
                for item in data]
        #
        cols = ['project_number', 'project_name',
                'phase_factor','group_factor','project_factor',
                'group_name', 'group_level', 'asset_name',
                'component_name', 'assembly_name',
                'item_number', 'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance',
                'weight_code_factor', 'gross',
                'cog_x', 'cog_y', 'cog_z', 'group_predecessor']        
        dfnew = self.db.DataFrame(data, columns=cols)
        return dfnew
    #
    # ---------------------------------
    #
#
#
class ZoneCurrentItemReport(ReportQuery):
    __slots__ = ['_url', '_db_name', 'db', 'builder',
                 '_zone_number','_component_number',
                 'zone', '_weight', '_item']

    def __init__(self, assembly_number: int,
                 component_number: int,
                 url: str):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
        self._zone_number = assembly_number
        #self._installed = installed
    #
    # ---------------------------------
    #
    def _pull_df(self):
        """ """
        query2 = self._query_assembly()
        query2['where'].extend([f'AssetAssembly.component_number = {self._component_number}'])
        query2['and_where'].extend([f'AssetAssembly.number = {self._zone_number}',
                                    "ItemStatus.installed = 1"])
        table2 = self.builder.table(query2)
        data = self.pull(table2, fetchall=True)
        #
        #if self._installed:
        #    1 / 0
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

