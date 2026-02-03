# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
#from collections.abc import Mapping
#from dataclasses import dataclass
#from typing import NamedTuple
#import datetime

# package imports
from pyweight.database.process.db_read import WCDB_read
#from pyweight.utils.sqlwrap.utils import query_table
from pyweight.database.process.db_query import ReportQuery


class WeightGroupReport(ReportQuery):
    __slots__ = ['_url', 'db', 'builder',
                 '_project_number']

    def __init__(self, project_number: int,
                 url: str, installed: bool):
        """
        """
        super().__init__(url=url)
        self._project_number = project_number
        self._installed = installed
    #
    # -----------------------------------
    #
    def _pull_local(self, item:str = '*'):
        """ """
        table = (f"SELECT {item} \
                 FROM WeightGroup \
                 WHERE project_number = {self._project_number}; ")
        return self.pull(table, fetchall=True)    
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
        query2 = self._query_project_group(active=False)
        #
        query2['where'].extend([f'Project.number = {self._project_number}'])
        query2['and_where'].extend(["WeightGroupItem.active = 1"])
        query2['order'].extend(["AssetAssembly.number"])
        table2 = self.builder.table(query2)
        rows = self.pull(table2, fetchall=True)
        #
        if self._installed:
            query2 = self._query_project_group(active=False)
            #
            #query2['inner'].extend([('ItemStatus', 'ItemStatus.item_number = item.number')])
            query2['where'].extend([f'Project.number IS NOT {self._project_number}'])
            query2['and_where'].extend(['WeightGroupItem.active = 1',
                                        'ItemStatus.project_number IS NOT NULL',
                                        'ItemStatus.installed = 1'])
            query2['order'].extend(["AssetAssembly.number"])
            table2 = self.builder.table(query2)
            data = self.pull(table2, fetchall=True)
            rows.extend(data)
            #1 / 0
        #
        groups = self._groups()
        rows = [[*item[:-1], groups[item[-1]]] if item[-1]
                else [*item[:-1], '--']
                for item in rows]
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
        dfnew = self.db.DataFrame(rows, columns=cols)
        return dfnew

    #
    def _get_df(self):
        """ """
        dfnew = self._pull_df()
        #cols = ['group_number', 'group_name',
        #        'group_level', 'group_predecessor',
        #        'project_name', 'asset_name',
        #        'component_name', 'assembly_name',
        #        'item_name', 'mass_type',
        #        'unit', 'quantity', 'net', 'net_allowance', 'gross',
        #        'cog_x', 'cog_y', 'cog_z']
        return dfnew #.select(cols)
    #
    # -----------------------------------
    #
#    
#
class WeightGroupItemReport(ReportQuery):
    __slots__ = ['_url', 'db', 'builder',
                 '_group_number'] 

    def __init__(self, number: int,
                 project_number: int,
                 url: str,
                 installed: bool):
        """ """
        super().__init__(url=url)
        self._group_number = number
        self._project_number = project_number
        self._installed = installed
    #
    # -----------------------------------
    #
    #def _pull_local(self, item:str = '*'):
    #    """ """
    #    1/0
    #    table = f"SELECT {item} FROM WeightGroup\
    #              WHERE number = {self._group_number}; "
    #    return self.pull(table, fetchall=True)
    #
    # -----------------------------------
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
        query2 = self._query_project_group(active=False)
        #
        query2['where'].extend([f'WeightGroup.number = {self._group_number}'])
        query2['and_where'].extend(["WeightGroupItem.active = 1"])
        query2['order'].extend(["AssetAssembly.number"])
        table2 = self.builder.table(query2)
        rows = self.pull(table2, fetchall=True)
        #
        if self._installed:
            query2 = self._query_project_group(active=False)
            #query2['inner'].extend([('ItemStatus', 'ItemStatus.item_number = item.number')])
            query2['where'].extend([f'Project.number IS NOT {self._project_number}'])
            query2['and_where'].extend(['WeightGroupItem.active = 1',
                                        'ItemStatus.project_number IS NOT NULL',
                                        'ItemStatus.installed = 1'])
            query2['order'].extend(["AssetAssembly.number"])
            table2 = self.builder.table(query2)
            data1 = self.pull(table2, fetchall=True)
            rows.extend(data1)
            #1 / 0
        #
        # find predecessors
        query2 = self._query_project_predecessor(active=False)
        #
        query2['where'].extend([f'WeightGroup.number = {self._group_number}'])
        query2['and_where'].extend(["WeightGroupItem.active = 1"])
        query2['order'].extend(["AssetAssembly.number"])
        table2 = self.builder.table(query2)
        rows1 = self.pull(table2, fetchall=True)
        # add two tables
        rows.extend(rows1)
        #
        if self._installed:
            query2 = self._query_project_predecessor(active=False)
            #query2['inner'].extend([('ItemStatus', 'ItemStatus.item_number = item.number')])
            query2['where'].extend([f'Project.number IS NOT {self._project_number}'])
            query2['and_where'].extend(['WeightGroupItem.active = 1',
                                        'ItemStatus.project_number IS NOT NULL',
                                        'ItemStatus.installed = 1'])
            query2['order'].extend(["AssetAssembly.number"])
            table2 = self.builder.table(query2)
            data2 = self.pull(table2, fetchall=True)
            # add two tables
            rows.extend(data2)
        #
        groups = self._groups()
        rows = [[*item[:-1], groups[item[-1]]] if item[-1]
                else [*item[:-1], '--']
                for item in rows]
        #
        #cols = ['project_number', 'project_name',
        #        'group_name', 'group_level', 'asset_name',
        #        'component_name', 'assembly_name',
        #        'item_number', 'item_name', 'mass_type',
        #        'unit', 'quantity', 'net', 'net_allowance', 'gross',
        #        'cog_x', 'cog_y', 'cog_z', 'group_predecessor']
        
        cols = ['project_number', 'project_name',
                'phase_factor','group_factor','project_factor',
                'group_name', 'group_level', 'asset_name',
                'component_name', 'assembly_name',
                'item_number', 'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance',
                'weight_code_factor', 'gross',
                'cog_x', 'cog_y', 'cog_z', 'group_predecessor']          
        dfnew = self.db.DataFrame(rows, columns=cols)
        return dfnew
    #
    def _get_df(self):
        """ """
        dfnew = self._pull_df()
        #cols = ['group_number', 'group_name',
        #        'group_level', 'group_predecessor',
        #        'project_name', 'asset_name',
        #        'component_name', 'assembly_name',
        #        'item_name', 'mass_type',
        #        'unit', 'quantity', 'net', 'net_allowance', 'gross',
        #        'cog_x', 'cog_y', 'cog_z']
        return dfnew #.select(cols)
    #
    # -----------------------------------
    #
#
#
#
#
class WeightGroupReportX(WCDB_read):
    """ """
    __slots__ = ['_url', '_db_name',
                 '_group', '_column']

    def __init__(self, url: str|None=None):
        """
        """
        super().__init__(url=url)
    #
    def __call__(self, group: list|str, columns: list|str = '*'):
        """ """
        if isinstance(group, str):
            group = [group]
        self._group = group
        self._column = columns
        return self
    #
    def _pull_item(self, group:str):
        """ """
        table = (f"SELECT WeightGroup.name, \
                        Asset.name,\
                        AssetAssembly.name, AssetAssembly.number,\
                        Item.name, IndustryDiscipline.name,\
                        WeightGroupItem.number_off, WeightGroupItem.factor,\
                        IndustryCodeWeight.factor,\
                        ItemMass.mass_type, \
                        Mass.unit, Mass.quantity, \
                        Mass.net, Mass.net_allowance,\
                        Mass.net * (1 + Mass.net_allowance) AS gross,\
                        CASE \
                            WHEN mass_cog.system = 'local'\
                                 THEN mass_cog.x + asset_coord.x\
                            ELSE mass_cog.x\
                        END AS lcg,\
                        CASE \
                            WHEN mass_cog.system = 'local'\
                                 THEN mass_cog.y + asset_coord.y\
                            ELSE mass_cog.y\
                        END AS tcg,\
                        CASE \
                            WHEN mass_cog.system = 'local'\
                                 THEN mass_cog.z + asset_coord.z\
                            ELSE mass_cog.z\
                        END AS vcg\
                    FROM WeightGroup \
                    INNER JOIN WeightGroupItem ON WeightGroup.number = WeightGroupItem.group_number\
                    INNER JOIN Item ON Item.number = WeightGroupItem.item_number\
                    INNER JOIN ItemMass ON Item.number = ItemMass.item_number\
                    INNER JOIN Mass ON Mass.number = ItemMass.mass_number\
                    INNER JOIN CoG mass_cog ON mass_cog.number = Mass.cog_number\
                    INNER JOIN Asset ON Asset.number = WeightGroup.asset_number\
                    INNER JOIN Coordinate asset_coord ON asset_coord.number = Asset.coord_number\
                    INNER JOIN ItemStatus ON Item.number = ItemStatus.item_number\
                    INNER JOIN IndustryCodeWeight ON IndustryCodeWeight.number = ItemStatus.weight_code_number\
                    INNER JOIN AssetAssembly ON AssetAssembly.number = Item.assembly_number\
                    INNER JOIN ItemDiscipline ON Item.number = ItemDiscipline.item_number\
                    INNER JOIN IndustryDiscipline ON IndustryDiscipline.number = ItemDiscipline.discipline_number\
                    WHERE WeightGroup.name = '{group}'\
                ;")
        rows = self.pull(table, fetchall=True)
        return rows
    #
    def _pull_asset(self,group:str):
        """ """
        1/0
    #
    # ---------------------------------
    #
    def _get_df(self):
        """ """
        column =['group', 'asset', 'zone', 'zone_number',
                 # 'asset_coord_number', 'asset_x', 'asset_y', 'asset_z', 'asset_system', 'asset_reference',
                 'item', 'discipline', 'number_off', 'factor', 'code_weight_factor',
                 'mass_type', 'unit', 'quantity', 'net', 'net_allowance', 'gross',
                 #'coord_number', 'coord_x', 'coord_y', 'coord_z', 'coord_system', 'coord_reference',
                 'lcg', 'tcg', 'vcg']
        #
        groups = []
        for item in self._group:
            groups.extend(self._pull_item(item))
        df = self.db.DataFrame(groups, columns=column) #.to_native()
        #
        # Calculation
        #df = df.with_columns(self.db.when(self.db.col('coord_system') == 'local').then(
        #    self.db.col('coord_x') + self.db.col('asset_x')).otherwise(self.db.col('coord_x')).alias("lcg"))
        #df = df.with_columns(self.db.when(self.db.col('coord_system') == 'local').then(
        #    self.db.col('coord_y') + self.db.col('asset_y')).otherwise(self.db.col('coord_y')).alias("tcg"))
        #df = df.with_columns(self.db.when(self.db.col('coord_system') == 'local').then(
        #    self.db.col('coord_z') + self.db.col('asset_z')).otherwise(self.db.col('coord_z')).alias("vcg"))
        #
        #df = df.with_columns(self.db.when(self.db.col('mass_type') == 'unit').then(
        #    self.db.col('mass') * self.db.col('quantity')).alias("net"))
        #
        df = df.with_columns(self.db.lit("global").alias("system"))
        #df = df.with_columns(self.db.col('coord_reference').alias("reference"))
        #
        df = df.with_columns((self.db.col("gross") * self.db.col("lcg")).alias("GWxLCG"))
        df = df.with_columns((self.db.col("gross") * self.db.col("tcg")).alias("GWxTCG"))
        df = df.with_columns((self.db.col("gross") * self.db.col("vcg")).alias("GWxVCG"))
        #
        #return df.drop(['asset_coord_number', 'asset_x', 'asset_y', 'asset_z', 'asset_system', 'asset_reference',
        #                'coord_number', 'coord_x', 'coord_y', 'coord_z', 'coord_system', 'coord_reference'])
        return df
    # ---------------------------------
    #
    @property
    def summary(self):
        """ """
        df = self._get_df()
        #df = df.with_columns((self.db.col("gross") * self.db.col("lcg")).alias("GWxLCG"))
        #                        #).group_by("a").agg(self.db.sum("d"))
        #
        #df = df.with_columns((self.db.col("gross") * self.db.col("tcg")).alias("GWxTCG"))
        #df = df.with_columns((self.db.col("gross") * self.db.col("vcg")).alias("GWxVCG"))
        #
        return SummaryOutput(df)
    #
    @property
    def envelope(self):
        """ """
        df_group = self._get_df()
        1 / 0
    #
    # ---------------------------------
#