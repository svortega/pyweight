# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
from collections import deque
#from collections.abc import Mapping
#from dataclasses import dataclass
#from typing import NamedTuple
#import datetime

# package imports
from pyweight.database.process.db_read import WCDB_read
#from pyweight.postprocess.utils.main import SummaryOutput
#from pyweight.utils.sqlwrap.utils import query_table

#
# -----------------------------------
#
class QueryBasic(WCDB_read):
    __slots__ = ['_url', 'db', 'builder']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
    #
    # -----------------------------------
    #
    def _query(self) -> dict:
        """ """
        table = {'select': deque(['Item.name', 'ItemMass.mass_type',
                                  'Mass.unit', 'Mass.quantity',
                                  'Mass.net', 'Mass.net_allowance',
                                  'BranchCodeWeight.factor AS weight_code_factor',
                                  'BranchCodeWeight.factor * Mass.net * (1 + Mass.net_allowance) AS gross,']),
                 'case': deque([([('Mass.datum_number IS NULL', 'CoG.x')], 'CoG.x + Coordinate.x', 'cog_x'),
                                ([('Mass.datum_number IS NULL', 'CoG.y')], 'CoG.y + Coordinate.y', 'cog_y'),
                                ([('Mass.datum_number IS NULL', 'CoG.z')], 'CoG.z + Coordinate.z', 'cog_z'),]),
                 'from': deque([]),
                 'inner': deque([('ItemMass', 'ItemMass.item_number = item.number'),
                                 ('Mass', 'Mass.number = ItemMass.mass_number'),
                                 ('CoG', 'CoG.number = Mass.cog_number'),
                                 ('Coordinate', 'Coordinate.number = Mass.datum_number'),
                                 ('ItemStatus', 'ItemStatus.item_number = item.number'),
                                 ('BranchCodeWeight', 'BranchCodeWeight.number = ItemStatus.weight_code_number')]),
                 'where': deque([]),
                 'and_where': deque([]),
                 'not_where': deque([]),
                 'group_by': deque([]),
                 'order': deque([]),
                 }
        return table
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        dfnew = self._pull_df()
        return dfnew
    #
    # -----------------------------------
    #
#
# -----------------------------------
#
class ReportQuery(QueryBasic):
    __slots__ = ['_url', 'db', 'builder']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
    #
    # -----------------------------------
    #
    def _groups(self)-> dict:
        """ """
        table = f"SELECT * FROM WeightGroup; "
        groups = self.pull(table, fetchall=True)
        groups = {item[0]: item[1] for item in groups}
        return groups
    #
    # -----------------------------------
    #
    def _query_asset(self) -> dict:
        """ """
        query2 = self._query()
        query2['select'].extendleft(reversed(['Asset.number', 'Asset.name',
                                              'AssetComponent.name', 'AssetAssembly.name']))
        
        query2['case'].extend([([('ItemStatus.installed is not null', 'Project.name')], 0, 'project_name'),
                               ([('ItemStatus.installed is not null', 'ProjectPhase.factor')], 1.0, 'project_factor'), 
                               ])
        
        query2['from'].extendleft(["Asset"])
        query2['inner'].extendleft(reversed([('AssetComponent', 'Asset.number = AssetComponent.asset_number'),
                                             ('AssetAssembly', 'AssetComponent.number = AssetAssembly.component_number'),
                                             ('Item', 'Item.assembly_number = AssetAssembly.number'),
                                             #('ItemStatus', 'ItemStatus.item_number = item.number')
                                             ('Project', 'ItemStatus.project_number = Project.number'),
                                             ('WeightGroup', 'Project.number = WeightGroup.project_number'),
                                             ('WeightGroupPhase', 'WeightGroupPhase.group_number = WeightGroup.number'),
                                             ('ProjectPhase', 'ProjectPhase.number = WeightGroupPhase.phase_number'),                                             
                                             ]))
        query2['order'].extendleft(["AssetAssembly.number"])
        return query2
    #
    #
    def _query_component(self) -> dict:
        """ """
        query2 = self._query()
        #
        query2['select'].extendleft(reversed(['AssetComponent.number', 'AssetComponent.name',
                                              'AssetAssembly.name']))
        
        query2['case'].extend([([('ItemStatus.installed is not null', 'Project.name')], 0, 'project_name'),
                               ([('ItemStatus.installed is not null', 'ProjectPhase.factor')], 1.0, 'project_factor'), 
                               ])
        
        query2['from'].extend(["AssetComponent"])
        query2['inner'].extendleft(reversed([('AssetAssembly', 'AssetComponent.number = AssetAssembly.component_number'),
                                             ('Item', 'Item.assembly_number = AssetAssembly.number'),
                                             #('ItemStatus', 'ItemStatus.item_number = item.number'),
                                             ('Project', 'ItemStatus.project_number = Project.number'),
                                             #
                                             ('WeightGroup', 'Project.number = WeightGroup.project_number'),
                                             ('WeightGroupPhase', 'WeightGroupPhase.group_number = WeightGroup.number'),
                                             ('ProjectPhase', 'ProjectPhase.number = WeightGroupPhase.phase_number'),
                                             ]))
        #query2['order'].extend(["AssetComponent.number"])
        #
        #
        return query2    
    #
    #
    def _query_assembly(self) -> dict:
        """ """
        query2 = self._query()
        
        query2['select'].extendleft(reversed(['AssetAssembly.number', 'AssetAssembly.name']))
        
        query2['case'].extend([([('ItemStatus.installed is not null', 'Project.name')], 0, 'project_name'),
                               ([('ItemStatus.installed is not null', 'ProjectPhase.factor')], 1.0, 'project_factor'), 
                               ])
        
        query2['from'].extend(["AssetAssembly"])
        query2['inner'].extendleft(reversed([('Item', 'Item.assembly_number = AssetAssembly.number'),
                                             #('ItemStatus', 'ItemStatus.item_number = item.number'),
                                             ('Project', 'ItemStatus.project_number = Project.number'),
                                             #
                                             ('WeightGroup', 'Project.number = WeightGroup.project_number'),
                                             ('WeightGroupPhase', 'WeightGroupPhase.group_number = WeightGroup.number'),
                                             ('ProjectPhase', 'ProjectPhase.number = WeightGroupPhase.phase_number'),                                             
                                             ]))
        query2['order'].extend(["AssetAssembly.number"])
        return query2    
    #
    #
    def _query_item(self) -> dict:
        """ """
        query2 = self._query()      
        query2['select'].extendleft(reversed(['Item.number']))
        query2['case'].extend([([('ItemStatus.installed = 1', 'Project.name')], 0, 'project_name')])
        query2['from'].extend(["Item"])
        query2['inner'].extendleft(reversed([#('ItemStatus', 'ItemStatus.item_number = item.number'),
                                             ('Project', 'ItemStatus.project_number = Project.number')]))
        query2['order'].extend(["Item.number"])
        return query2
    #
    # -----------------------------------
    #
    def _query_group(self) -> dict:
        """ """
        table = {'select': deque(['WeightGroup.number', 'WeightGroup.name',
                                  'Project.name', 'ProjectPhase.name',
                                  'Asset.name', 'AssetComponent.name']),
                 'case': deque([]),
                 'from': deque(['WeightGroup']),
                 'inner': deque([('WeightGroupPhase', 'WeightGroupPhase.group_number = WeightGroup.number'),
                                 ('WeightGroupBreakdown', 'WeightGroupBreakdown.group_number = WeightGroup.number'),
                                 ('Project', 'WeightGroup.project_number = Project.number'),
                                 ('ProjectPhase', 'WeightGroupPhase.phase_number = ProjectPhase.number'),
                                 ('Asset', 'Asset.number = WeightGroup.asset_number'),
                                 ('AssetComponent', 'AssetComponent.number = WeightGroupBreakdown.component_number')]),
                 'where': deque([]),
                 'and_where': deque([]),
                 'not_where': deque([]),
                 'group_by': deque([]),
                 'order': deque([]),
                 }
        return table
    #
    # -----------------------------------
    #
    #
    # -----------------------------------
    #
    #
    def _query_project_basic(self) -> dict:
        """ """
        query2 = self._query()
        query2['select'].extendleft(reversed(['Project.number', 'Project.name',
                                              'ProjectPhase.factor AS phase_factor',
                                              'WeightGroupItem.factor AS group_factor',
                                              'ProjectPhase.factor * WeightGroupItem.factor AS project_factor',
                                              'WeightGroup.name', 'WeightGroupBreakdown.level',
                                              'Asset.name',
                                              'AssetComponent.name', 'AssetAssembly.name',
                                              'Item.number']))
        query2['case'].extend([([('WeightGroupBreakdown.group_predecessor is not null',
                                  'WeightGroupBreakdown.group_predecessor')], 0, 'predecessor')])
        #
        query2['from'].extend(["Project"])
        query2['inner'].extendleft(reversed([('WeightGroup', 'Project.number = WeightGroup.project_number'),
                                             ('WeightGroupBreakdown','WeightGroup.number = WeightGroupBreakdown.group_number'),
                                             ('WeightGroupItem', 'WeightGroup.number = WeightGroupItem.group_number'),
                                             ('Item', 'Item.number = WeightGroupItem.item_number'),
                                             ('AssetComponent', 'AssetComponent.number = Item.component_number'),
                                             ('AssetAssembly', 'AssetAssembly.number = Item.assembly_number'),
                                             ('Asset', 'Asset.number = AssetComponent.asset_number'),
                                             ('WeightGroupPhase', 'WeightGroupPhase.group_number = WeightGroup.number'),
                                             ('ProjectPhase', 'ProjectPhase.number = WeightGroupPhase.phase_number'),
                                             ]))
        #
        return query2
    #
    def _query_project(self, active:bool=True) -> dict:
        """ """
        query2 = self._query_project_basic()
        #query2['select'].extendleft(reversed(['Project.number', 'Project.name',
        #                                      'WeightGroup.name', 'WeightGroupBreakdown.level',
        #                                      'Asset.name',
        #                                      'AssetComponent.name', 'AssetAssembly.name',
        #                                      'Item.number']))
        #query2['case'].extend([([('WeightGroupBreakdown.group_predecessor is not null',
        #                          'WeightGroupBreakdown.group_predecessor')], 0, 'predecessor')])
        #query2['from'].extend(["Project"])
        #query2['inner'].extendleft(reversed([('WeightGroup', 'Project.number = WeightGroup.project_number'),
        #                                     ('WeightGroupBreakdown','WeightGroup.number = WeightGroupBreakdown.group_number'),
        #                                     ('WeightGroupItem', 'WeightGroup.number = WeightGroupItem.group_number'),
        #                                     ('Item', 'Item.number = WeightGroupItem.item_number'),
        #                                     ('AssetComponent', 'AssetComponent.number = Item.component_number'),
        #                                     ('AssetAssembly', 'AssetAssembly.number = Item.assembly_number'),
        #                                     ('Asset', 'Asset.number = AssetComponent.asset_number')
        #                                     ]))
        query2['order'].extend(["Project.number"])
        if active:
            query2['where'].extend(["WeightGroupItem.active = 1"])
        #1/0
        return query2 
    #
    #
    def _query_project_group(self, active:bool=True) -> dict:
        """ """
        query2 = self._query_project_basic()
        #query2 = self._query()
        #query2['select'].extendleft(reversed(['Project.number', 'Project.name',
        #                                      'WeightGroup.name','WeightGroupBreakdown.level',
        #                                      'Asset.name',
        #                                      'AssetComponent.name', 'AssetAssembly.name',
        #                                      'Item.number']))
        #query2['case'].extend([([('WeightGroupBreakdown.group_predecessor is not null',
        #                          'WeightGroupBreakdown.group_predecessor')], 0, 'predecessor')])
        #query2['from'].extend(["WeightGroup"])
        #query2['inner'].extendleft(reversed([('Project', 'Project.number = WeightGroup.project_number'),
        #                                     ('WeightGroupBreakdown', 'WeightGroup.number = WeightGroupBreakdown.group_number'),
        #                                     ('WeightGroupItem', 'WeightGroupBreakdown.group_number = WeightGroupItem.group_number'),
        #                                     ('Item', 'Item.number = WeightGroupItem.item_number'),
        #                                     ('AssetComponent', 'AssetComponent.number = Item.component_number'),
        #                                     ('AssetAssembly', 'AssetAssembly.number = Item.assembly_number'),
        #                                     ('Asset', 'Asset.number = AssetComponent.asset_number')
        #                                     ]))
        query2['order'].extend(["WeightGroup.number"])
        if active:
            query2['and_where'].extend(["WeightGroupItem.active = 1"])
        return query2 
    #
    #
    def _query_project_predecessor(self, active:bool=True) -> dict:
        """ """
        query2 = self._query()
        #query2['select'].extendleft(reversed(['Project.number', 'Project.name',
        #                                      'WeightGroup.name','WeightGroupBreakdown.level',
        #                                      'Asset.name',
        #                                      'AssetComponent.name', 'AssetAssembly.name',
        #                                      'Item.number']))
        #query2['case'].extend([([('WeightGroupBreakdown.group_predecessor is not null',
        #                          'WeightGroupBreakdown.group_predecessor')], 0, 'predecessor')])
        #
        query2['select'].extendleft(reversed(['Project.number', 'Project.name',
                                              'ProjectPhase.factor AS phase_factor',
                                              'WeightGroupItem.factor AS group_factor',
                                              'ProjectPhase.factor * WeightGroupItem.factor AS project_factor',
                                              'WeightGroup.name', 'WeightGroupBreakdown.level',
                                              'Asset.name',
                                              'AssetComponent.name', 'AssetAssembly.name',
                                              'Item.number']))
        query2['case'].extend([([('WeightGroupBreakdown.group_predecessor is not null',
                                  'WeightGroupBreakdown.group_predecessor')], 0, 'predecessor')])
        #
        query2['from'].extend(["WeightGroup"])
        query2['inner'].extendleft(reversed([('Project', 'Project.number = WeightGroup.project_number'),
                                             ('WeightGroupBreakdown', 'WeightGroup.number = WeightGroupBreakdown.group_predecessor'),
                                             ('WeightGroupItem', 'WeightGroupBreakdown.group_number = WeightGroupItem.group_number'),
                                             ('Item', 'Item.number = WeightGroupItem.item_number'),
                                             ('AssetComponent', 'AssetComponent.number = Item.component_number'),
                                             ('AssetAssembly', 'AssetAssembly.number = Item.assembly_number'),
                                             ('Asset', 'Asset.number = AssetComponent.asset_number'), 
                                             ('WeightGroupPhase', 'WeightGroupPhase.group_number = WeightGroup.number'),
                                             ('ProjectPhase', 'ProjectPhase.number = WeightGroupPhase.phase_number'),                                             
                                             ]))
        #
        query2['order'].extend(["WeightGroup.number"])
        if active:
            query2['and_where'].extend(["WeightGroupItem.active = 1"])
        return query2 
    #
    #
    def _query_project_asset(self, active:bool=True) -> dict:
        """ """
        query2 = self._query_project_basic()
        #query2 = self._query()
        #query2['select'].extendleft(reversed(['Project.number', 'Project.name',
        #                                      'WeightGroup.name', 'WeightGroupBreakdown.level',
        #                                      'Asset.name',
        #                                      'AssetComponent.name', 'AssetAssembly.name',
        #                                      'Item.number']))
        #query2['case'].extend([([('WeightGroupBreakdown.group_predecessor is not null',
        #                          'WeightGroupBreakdown.group_predecessor')], 0, 'predecessor')])
        #query2['from'].extendleft(["Project"])
        #query2['inner'].extendleft(reversed([('WeightGroup', 'Project.number = WeightGroup.project_number'),
        #                                     ('WeightGroupBreakdown', 'WeightGroup.number = WeightGroupBreakdown.group_number'),
        #                                     ('WeightGroupItem', 'WeightGroupBreakdown.group_number = WeightGroupItem.group_number'),
        #                                     ('Item', 'Item.number = WeightGroupItem.item_number'),
        #                                     ('AssetComponent', 'AssetComponent.number = Item.component_number'),
        #                                     ('AssetAssembly', 'AssetAssembly.number = Item.assembly_number'),
        #                                     ('Asset', 'Asset.number = AssetComponent.asset_number')]))
        #query2['order'].extendleft(["Project.number"])
        if active:
            query2['and_where'].extend(["WeightGroupItem.active = 1"])
        return query2
    #
    # -----------------------------------
    #
#
# -----------------------------------
#
class ReadQuery(QueryBasic):
    __slots__ = ['_url', 'db', 'builder']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
    #
    # -----------------------------------
    #
    #
    # -----------------------------------
    #
    def _query_item(self) -> dict:
        """ """
        query2 = self._query()
        #query2['select'].extendleft(reversed(['Equipment.number', 'Equipment.name']))
        #query2['case'].extend([([('ItemStatus.installed = 1', 'Project.name')], 0, 'project_name')])
        query2['case'].extend([([('ItemStatus.installed is not null', 'Project.name')], 0, 'project_name'),
                               ([('ItemStatus.installed is not null', 'ProjectPhase.factor')], 1.0, 'project_factor'),
                               ])
        #query2['from'].extend(["Equipment"])
        #query2['inner'].extend([('ItemEquipment', 'ItemEquipment.equipment_number = Equipment.number')])
        #query2['inner'].extend([('Item', 'Item.number = ItemEquipment.item_number')])
        query2['inner'].extendleft(reversed([#('ItemEquipment', 'ItemEquipment.equipment_number = Equipment.number'),
                                             #('Item', 'Item.number = ItemEquipment.item_number'),
                                             ('Project', 'ItemStatus.project_number = Project.number'),
                                             ('WeightGroup', 'Project.number = WeightGroup.project_number'),
                                             ('WeightGroupPhase', 'WeightGroupPhase.group_number = WeightGroup.number'),
                                             ('ProjectPhase', 'ProjectPhase.number = WeightGroupPhase.phase_number'),
                                             ]))
        return query2
    #
    #
    # -----------------------------------
    #
    def _query_equipment(self) -> dict:
        """ """
        query2 = self._query_item()
        query2['from'].extend(["Equipment"])
        query2['select'].extendleft(reversed(['Equipment.number', 'Equipment.name',
                                              'Shape.*']))
        query2['inner'].extend(reversed([('ItemEquipment', 'ItemEquipment.equipment_number = Equipment.number'),
                                         ('Item', 'Item.number = ItemEquipment.item_number'),
                                         ('EquipmentShape', 'EquipmentShape.equipment_number = Equipment.number'),
                                         ('Shape', 'Shape.number = EquipmentShape.shape_number'),]))
        return query2
    #
    # -----------------------------------
    #
    #
    # -----------------------------------
    #
