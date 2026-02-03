# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
#from collections.abc import Mapping
#from dataclasses import dataclass
#import datetime
#from random import shuffle

# package imports
from pyweight.database.process.db_query import ReportQuery
from pyweight.utils.sqlwrap.main import GeneralSQL #, SQLdb
from pyweight.wcm.process.item.main import ItemBasic
#from pyweight.postprocess.asset.main import AssetReport, ComponentItemReport
from pyweight.wcm.process.asset.zone import ZoneBasic, ItemZoneBasic

#
class AssetProjectReport(ReportQuery):
    __slots__ = ['_url', 'db', 'builder',
                 '_project_number', '_installed']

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
    #@property
    #def df(self):
    #    """ """
    #    df = self._get_df()
    #    return df.to_native()
    #
    #
    #
    def _pull_df(self):
        """
        ['number', 'name', 'organization', 'latitude', 'longitude',
        'timestamp', 'originator', 'description']
        """
        query2 = self._query_project_asset(active=False)
        #
        query2['where'].extend([f'Project.number = {self._project_number}'])
        query2['and_where'].extend(["WeightGroupItem.active = 1"])
        query2['order'].extend(["WeightGroup.number", 'AssetAssembly.number'])
        #
        table2 = self.builder.table(query2)
        data = self.pull(table2, fetchall=True)
        #
        if self._installed:
            query2 = self._query_project_asset(active=False)
            #query2['inner'].extend([('ItemStatus', 'ItemStatus.item_number = item.number')])
            query2['where'].extend([f'Project.number IS NOT {self._project_number}'])
            query2['and_where'].extend(['WeightGroupItem.active = 1',
                                        'ItemStatus.project_number IS NOT NULL',
                                        'ItemStatus.installed = 1'])
            query2['order'].extend(["WeightGroup.number", 'AssetAssembly.number'])
            #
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
    def _get_df(self):
        """ """
        dfnew = self._pull_df()
        #cols = ['project_number', 'project_name',
        #        'group_name',
        #        'group_level', 'group_predecessor',
        #        'asset_name',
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
class AssetItemProjectReport(ReportQuery):
    __slots__ = ['_url', 'db', 'builder',
                 '_asset_number', '_project_number']

    def __init__(self, asset_number: int,
                 project_number: int,
                 url: str, installed: bool):
        """
        """
        super().__init__(url=url)
        self._project_number = project_number
        self._asset_number = asset_number
        self._installed = installed
    #
    #
    # -----------------------------------
    #
    #@property
    #def df(self):
    #    """ """
    #    df = self._get_df()
    #    return df.to_native()
    #
    #
    def _pull_df(self):
        """
        ['number', 'name', 'organization', 'latitude', 'longitude',
        'timestamp', 'originator', 'description']
        """
        query2 = self._query_project_asset(active=False)
        #
        query2['where'].extend([f'Project.number = {self._project_number}'])
        query2['and_where'].extend([f"Asset.number = {self._asset_number}"])
        query2['and_where'].extend(["WeightGroupItem.active = 1"])
        query2['order'].extend(["WeightGroup.number", 'AssetAssembly.number'])
        #
        table2 = self.builder.table(query2)
        data = self.pull(table2, fetchall=True)
        #
        if self._installed:
            query2 = self._query_project_asset(active=False)
            #query2['inner'].extend([('ItemStatus', 'ItemStatus.item_number = item.number')])
            query2['where'].extend([f'Asset.number = {self._asset_number}'])
            query2['and_where'].extend(['WeightGroupItem.active = 1',
                                        f'Project.number IS NOT {self._project_number}',
                                        'ItemStatus.project_number IS NOT NULL',
                                        'ItemStatus.installed = 1'])
            table2 = self.builder.table(query2)
            data2 = self.pull(table2, fetchall=True)
            data.extend(data2)
        #
        #table = f"SELECT * FROM WeightGroup; "
        #groups = self.pull(table, fetchall=True)
        #groups = {item[0]: item[1] for item in groups}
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
    def _get_df(self):
        """ """
        dfnew = self._pull_df()
        #cols = ['project_number', 'project_name',
        #        'group_name',
        #        'group_level', 'group_predecessor',
        #        'asset_name',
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
class ComponentProjectReport(ReportQuery):
    __slots__ = ['_url', 'db', 'builder', '_asset_number',
                 '_project_number', '_component_number']

    def __init__(self, component_number: int,
                 project_number: int,
                 asset_number: int,
                 url: str, installed: bool):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
        self._project_number = project_number
        self._asset_number = asset_number
        self._installed = installed
    #
    #
    # -----------------------------------
    #
    #
    # -----------------------------------
    #
    def _pull_df(self):
        """
        ['number', 'name', 'organization', 'latitude', 'longitude',
        'timestamp', 'originator', 'description']
        """
        query2 = self._query_project_asset(active=False)
        query2['where'].extend([f'Project.number = {self._project_number}'])
        query2['and_where'].extend([f"Asset.number = {self._asset_number}"])
        query2['and_where'].extend([f"AssetComponent.number = {self._component_number}"])
        query2['and_where'].extend(["WeightGroupItem.active = 1"])
        query2['order'].extend(["WeightGroup.number", 'AssetAssembly.number'])
        #
        table2 = self.builder.table(query2)
        rows = self.pull(table2, fetchall=True)        
        #
        if self._installed:
            1 / 0        
        #
        #table = f"SELECT * FROM WeightGroup; "
        #groups = self.pull(table, fetchall=True)
        #groups = {item[0]: item[1] for item in groups}
        groups = self._groups()
        #
        rows = [[groups[item[0]],*item[1:-1], groups[item[-1]]] if item[-1]
                else [groups[item[0]], *item[1:-1], '--']
                for item in rows]
        #
        cols = ['project_number', 'project_name',
                'group_name', 'group_level', 'asset_name',
                'component_name', 'assembly_name',
                'item_number', 'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance', 'gross',
                'cog_x', 'cog_y', 'cog_z', 'group_predecessor']
        dfnew = self.db.DataFrame(rows, columns=cols)
        return dfnew

    #
    def _get_df(self):
        """ """
        dfnew = self._pull_df()
        cols = ['project_number', 'project_name',
                'group_name',
                'group_level', 'group_predecessor',
                'asset_name',
                'component_name', 'assembly_name',
                'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance', 'gross',
                'cog_x', 'cog_y', 'cog_z']
        return dfnew.select(cols)
    #
    # -----------------------------------
    #
#
#
# -----------------------------------
#
class AssemblyProjectReport(GeneralSQL):
    __slots__ = ['_url', '_component_number',
                 '_project_number', '_asset_number']

    def __init__(self, component_number: int,
                 project_number: int,
                 asset_number: int,
                 url: str, installed: bool):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
        self._project_number = project_number
        self._asset_number = asset_number
        self._installed = installed
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*')-> list|tuple:
        """ """
        table = f"SELECT AssetAssembly.{item} \
                  FROM AssetAssembly\
                  INNER JOIN AssetComponent on AssetComponent.number = AssetAssembly.component_number\
                  INNER JOIN Asset on Asset.number = AssetComponent.asset_number\
                  INNER JOIN WeightGroup on Asset.number = WeightGroup.asset_number\
                  WHERE AssetComponent.number = {self._component_number}\
                  AND Asset.number = {self._asset_number}\
                  AND WeightGroup.project_number = {self._project_number};"
        data = self.pull(table, fetchall=True)
        return data
    #
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int|str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return ZoneItemProjectReport(assembly_number=number,
                                         component_number=self._component_number,
                                         project_number=self._project_number,
                                         url=self._url)
        except ValueError:
            raise IndexError(f' Zone {name} not valid') 
    #
    #
    # ---------------------------------
    #
    def report(self):
        """ """
        return ZoneProjectReport(component_number=self._component_number,
                                 project_number=self._project_number,
                                 url=self._url)
    #
    # ---------------------------------
    #
    #
    #
    # ---------------------------------
    #
#
# -----------------------------------
# AssemblyBasic
class ZoneItemProjectReport(ZoneBasic):
    __slots__ = ['_url', '_db_name', 'db', 'builder',
                 '_component_number', '_assembly_number']

    def __init__(self, assembly_number: int,
                 component_number: int,
                 project_number: int,
                 url: str, installed: bool):
        """
        """
        super().__init__(component_number=component_number,
                         assembly_number=assembly_number,
                         url=url)
        #
        self._project_number = project_number
        self._installed = installed
        #
        self.item = ItemZoneReport(assembly_number=assembly_number,
                                  component_number=component_number,
                                  project_number=project_number,
                                  url=self._url)
        #
        self._get_zone()
    #
    #
    # -----------------------------------
    #
    def _pull_item(self, item: str = '*'):
        """
        [number, name, facility, item description]
        """
        table = f"SELECT AssetAssembly.{item} \
                  FROM AssetAssembly \
                  INNER JOIN AssetComponent on AssetComponent.number = AssetAssembly.component_number\
                  INNER JOIN Asset on Asset.number = AssetComponent.asset_number\
                  INNER JOIN WeightGroupBreakdown on AssetComponent.number = WeightGroupBreakdown.component_number\
                  INNER JOIN WeightGroup on WeightGroup.number = WeightGroupBreakdown.group_number\
                  WHERE AssetAssembly.number = {self._zone_number} \
                  AND AssetAssembly.component_number = {self._component_number}\
                  AND WeightGroup.project_number = {self._project_number};"
        #
        rows = self.pull(table, fetchall=True)
        return rows
    #
    # -----------------------------------
    #
    def _equipment_group(self):
        """ """
        # TODO: CoG in global system?
        # groups2 = groupby(group1, lambda x: x[0])
        #
        table = f"SELECT Equipment.name, item.name,\
                            CoG.x * Mass.unit / SUM(Mass.unit) as cog_x,\
                            CoG.y * Mass.unit / SUM(Mass.unit) as cog_y,\
                            CoG.z * Mass.unit / SUM(Mass.unit) as cog_z\
                            FROM item\
                            INNER JOIN ItemEquipment ON Item.number = ItemEquipment.item_number\
                            INNER JOIN Equipment ON Equipment.number = ItemEquipment.equipment_number\
                            INNER JOIN ItemMass ON Item.number = ItemMass.item_number\
                            INNER JOIN Mass ON Mass.number = ItemMass.mass_number\
                            INNER JOIN CoG ON CoG.number = Mass.cog_number\
                    WHERE Item.assembly_number = {self._zone_number} \
                    AND Item.component_number = {self._component_number}\
                    GROUP BY Equipment.name;"
        equipment = self.pull(table, fetchall=True)
        equipment = [[step or 0.0 for step in item]
                     for item in equipment]
        #
        return equipment
    #
    def _item_group(self):
        """ """
        # TODO: CoG in global system?
        #
        table = f"SELECT item.name,\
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
                                END AS cog_z \
                    FROM Item\
                        LEFT JOIN ItemEquipment ON Item.number = ItemEquipment.item_number\
                        INNER JOIN ItemMass ON Item.number = ItemMass.item_number\
                        INNER JOIN Mass ON Mass.number = ItemMass.mass_number\
                        INNER JOIN CoG ON CoG.number = Mass.cog_number\
                        INNER JOIN Coordinate ON Coordinate.number = Mass.datum_number\
                    WHERE Item.assembly_number = {self._zone_number} \
                    AND Item.component_number = {self._component_number}\
                    AND ItemEquipment.equipment_number IS NULL;"
        items = self.pull(table, fetchall=True)
        items = [[step or 0.0 for step in item]
                 for item in items]
        #
        return items
    #
    # -----------------------------------
    #
    @property
    def equipments(self):
        """ """
        table = f"SELECT Equipment.name, Equipment.number\
                            FROM item\
                            INNER JOIN ItemEquipment ON Item.number = ItemEquipment.item_number\
                            INNER JOIN Equipment ON Equipment.number = ItemEquipment.equipment_number\
                    WHERE Item.assembly_number = {self._zone_number} \
                    AND Item.component_number = {self._component_number}\
                    GROUP BY Equipment.name;"
        rows = self.pull(table, fetchall=True)
        #
        equipment = {}
        for item in rows:
            equipment[item[0]] = EquipmentItem(number=item[1],
                                               url=self._url)
        #
        return equipment
    #
    # -----------------------------------
    #
    def report(self):
        """ """
        return ItemProjectReport(assembly_number=self._zone_number,
                                     component_number=self._component_number,
                                     project_number=self._project_number, 
                                     url=self._url)
    #
    # -----------------------------------
    #
#
# ----------------------------------
#
class ItemZoneReport(ItemZoneBasic):
    __slots__ = ['_url', '_db_name', '_component_number',
                 '_assembly_number']

    def __init__(self, assembly_number: int,
                 component_number: int,
                 project_number:int,
                 url: str, installed: bool):
        """
        """
        super().__init__(assembly_number,
                         component_number=component_number,
                         url=url)
        self._project_number = project_number
        self._installed = installed
    #
    # -----------------------------------
    #
    def _pull_local(self, item: str = '*') -> list | tuple:
        """
        """
        table = f"SELECT Item.{item} \
                  FROM Item \
                  INNER JOIN WeightGroupItem on Item.number = WeightGroupItem.item_number\
                  INNER JOIN WeightGroup on WeightGroup.number = WeightGroupItem.group_number\
                    WHERE Item.assembly_number ={self._assembly_number}\
                    AND WeightGroup.project_number = {self._project_number}\
                    AND Item.component_number = {self._component_number};"
        #
        rows = self.pull(table, fetchall=True)
        return rows
    #
    #
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return ItemBasicReport(number,
                                   assembly_number=self._assembly_number,
                                   component_number=self._component_number,
                                   project_number=self._project_number, 
                                   url=self._url)
        except ValueError:
            raise IndexError(f' Item {name} not valid')

    #
    # -----------------------------------
    #
    # -----------------------------------
    #
    def report(self):
        """ """
        return ItemProjectReport(assembly_number=self._assembly_number,
                                 component_number=self._component_number,
                                 project_number=self._project_number,
                                 url=self._url)
    #
    # -----------------------------------
    #
    def _pull_df(self):
        """ """
        table = f"SELECT Item.*, \
                         Organization.name, Asset.name, AssetComponent.name,\
                         AssetAssembly.name, OrganizationStaff.name\
                  FROM Item \
                    INNER JOIN ItemStatus on Item.number = ItemStatus.item_number\
                    INNER JOIN AssetAssembly on AssetAssembly.number = Item.assembly_number\
                    INNER JOIN AssetComponent on AssetComponent.number = AssetAssembly.component_number\
                    INNER JOIN Asset on AssetComponent.asset_number = Asset.number\
                    INNER JOIN AssetOrganization ON Asset.number = AssetOrganization.asset_number\
                    INNER JOIN Organization ON Organization.number = AssetOrganization.organization_number\
                    INNER JOIN OrganizationStaff on OrganizationStaff.organization_number = Organization.number\
                  AND Item.assembly_number ={self._assembly_number};"
                  #AND ItemStatus.flag_installed = 1;"
        data = self.pull(table, fetchall=True)
        return data
    #
    def _get_df(self):
        """ """
        data = self._pull_df()
        cols = ['number', 'name',
                'component_number', 'assembly_number',
                'tag', 'serial_number', 'document_number',
                'organization', 'asset', 'component',
                'assembly',  'originator']
                #'originator', 'timestamp']
        dfnew = self.db.DataFrame(data, columns=cols)
        #
        cols = ['number', 'name', 'tag', 'serial_number',
                'organization', 'asset', 'component',
                'assembly',  'originator']
        return dfnew.select(cols)
#
#
class ItemBasicReport(ItemBasic):
    __slots__ = ['_url', 'number', 'name',
                 '_assembly_number', '_component_number',
                 '_project_number']
    
    def __init__(self, number:int,
                 assembly_number: int,
                 component_number: int,
                 project_number:int,
                 url: str, installed: bool):
        """
        """
        self._assembly_number = assembly_number
        self._component_number = component_number
        self._project_number =  project_number
        self._installed = installed
        super().__init__(number, url=url)
    #
    # -----------------------------------
    #
    def _pull_item(self, item: str = '*'):
        """ """
        table = f"SELECT item.{item} \
                  FROM Item \
                  INNER JOIN WeightGroupItem on Item.number = WeightGroupItem.item_number\
                  INNER JOIN WeightGroup on WeightGroup.number = WeightGroupItem.group_number\
                  WHERE Item.number = {self.number}\
                  AND Item.component_number = {self._component_number}\
                  AND Item.assembly_number = {self._assembly_number}\
                  AND WeightGroup.project_number = {self._project_number}\
                  ;"
        # [number, name, discipline, docs, time, description]
        rows = self.pull(table)
        return rows
    #
    # -----------------------------------   
    #
    def report(self):
        """ """
        return ItemUnitProjectReport(number=self.number,
                                     assembly_number=self._assembly_number,
                                     component_number=self._component_number,
                                     project_number=self._project_number,
                                     url=self._url)
    #
    # ----------------------------------- 
    #
#
#
class ZoneProjectReport(ReportQuery):
    __slots__ = ['_url', '_db_name', 'db', 'builder',
                 '_component_number', '_project_number']

    def __init__(self,
                 component_number: int,
                 project_number: int,
                 url: str, installed: bool):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
        self._project_number = project_number
        self._installed = installed
    #
    # -----------------------------------
    #
    #
    def _pull_df(self):
        """
        ['number', 'name', 'organization', 'latitude', 'longitude',
        'timestamp', 'originator', 'description']
        """
        query2 = self._query_project_asset()
        query2['where'].extend([f'Project.number = {self._project_number}'])
        #query2['and_where'].extend([f"Asset.number = {self._asset_number}"])
        query2['and_where'].extend([f"AssetComponent.number = {self._component_number}"])
        query2['order'].extend(["WeightGroup.number", 'AssetAssembly.number'])
        #
        table2 = self.builder.table(query2)
        rows = self.pull(table2, fetchall=True)          
        #
        groups = self._groups()
        rows = [[groups[item[0]],*item[1:-1], groups[item[-1]]] if item[-1]
                else [groups[item[0]], *item[1:-1], '--']
                for item in rows]
        #
        cols = ['project_number', 'project_name',
                'group_name', 'group_level', 'asset_name',
                'component_name', 'assembly_name',
                'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance', 'gross',
                'cog_x', 'cog_y', 'cog_z', 'group_predecessor']
        dfnew = self.db.DataFrame(rows, columns=cols)
        return dfnew

    #
    def _get_df(self):
        """ """
        dfnew = self._pull_df()
        cols = ['project_number', 'project_name',
                'group_name',
                'group_level', 'group_predecessor',
                'asset_name',
                'component_name', 'assembly_name',
                'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance', 'gross',
                'cog_x', 'cog_y', 'cog_z']
        return dfnew.select(cols)
    #
    # -----------------------------------
    #
#
#
class ItemProjectReport(ReportQuery):
    __slots__ = ['_url', 'db', 'builder', '_assembly_number',
                 '_component_number', '_project_number']

    def __init__(self,
                 assembly_number: int,
                 component_number: int,
                 project_number: int,
                 url: str, installed: bool):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
        self._project_number = project_number
        self._assembly_number = assembly_number
        self._installed = installed
    #
    # -----------------------------------
    #
    #
    def _pull_df(self):
        """
        ['number', 'name', 'organization', 'latitude', 'longitude',
        'timestamp', 'originator', 'description']
        """
        query2 = self._query_project_asset()
        query2['where'].extend([f'Project.number = {self._project_number}'])
        query2['and_where'].extend([f"AssetComponent.number = {self._component_number}"])
        query2['and_where'].extend([f"AssetAssembly.number = {self._assembly_number}"])
        query2['order'].extend(["WeightGroup.number", 'AssetAssembly.number'])
        #
        table2 = self.builder.table(query2)
        rows = self.pull(table2, fetchall=True)        
        #
        groups = self._groups()
        rows = [[groups[item[0]],*item[1:-1], groups[item[-1]]] if item[-1]
                else [groups[item[0]], *item[1:-1], '--']
                for item in rows]
        #
        cols = ['project_number', 'project_name',
                'group_name', 'group_level', 'asset_name',
                'component_name', 'assembly_name',
                'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance', 'gross',
                'cog_x', 'cog_y', 'cog_z', 'group_predecessor']
        dfnew = self.db.DataFrame(rows, columns=cols)
        return dfnew

    #
    def _get_df(self):
        """ """
        dfnew = self._pull_df()
        cols = ['project_number', 'project_name',
                'group_name',
                'group_level', 'group_predecessor',
                'asset_name',
                'component_name', 'assembly_name',
                'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance', 'gross',
                'cog_x', 'cog_y', 'cog_z']
        return dfnew.select(cols)
    #
    # -----------------------------------
    #
#
#
#
class ItemUnitProjectReport(ReportQuery):
    __slots__ = ['_url', 'db', 'builder',
                 'number', '_assembly_number',
                 '_component_number', '_project_number']

    def __init__(self, number: int, 
                 assembly_number: int,
                 component_number: int,
                 project_number: int,
                 url: str, installed: bool):
        """
        """
        super().__init__(url=url)
        self.number = number
        self._component_number = component_number
        self._project_number = project_number
        self._assembly_number = assembly_number
        self._installed = installed
    #
    # -----------------------------------
    #
    #
    def _pull_df(self):
        """
        ['number', 'name', 'organization', 'latitude', 'longitude',
        'timestamp', 'originator', 'description']
        """
        query2 = self._query_project_asset()
        query2['where'].extend([f'Item.number = {self.number}'])
        query2['and_where'].extend([f"Project.number = {self._project_number}"])
        query2['and_where'].extend([f"AssetComponent.number = {self._component_number}"])
        query2['and_where'].extend([f"AssetAssembly.number = {self._assembly_number}"])
        query2['order'].extend(["WeightGroup.number", 'AssetAssembly.number'])
        #
        table2 = self.builder.table(query2)
        rows = self.pull(table2, fetchall=True)        
        #
        groups = self._groups()
        rows = [[groups[item[0]],*item[1:-1], groups[item[-1]]] if item[-1]
                else [groups[item[0]], *item[1:-1], '--']
                for item in rows]
        #
        cols = ['project_number', 'project_name',
                'group_name', 'group_level', 'asset_name',
                'component_name', 'assembly_name',
                'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance', 'gross',
                'cog_x', 'cog_y', 'cog_z', 'group_predecessor']
        dfnew = self.db.DataFrame(rows, columns=cols)
        return dfnew

    #
    def _get_df(self):
        """ """
        dfnew = self._pull_df()
        cols = ['project_number', 'project_name',
                'group_name',
                'group_level', 'group_predecessor',
                'asset_name',
                'component_name', 'assembly_name',
                'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance', 'gross',
                'cog_x', 'cog_y', 'cog_z']
        return dfnew.select(cols)
    #
    # -----------------------------------
    #