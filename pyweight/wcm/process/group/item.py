# Copyright (c) 2020 pyweight
#
# Python stdlib imports
from __future__ import annotations
#from typing import NamedTuple
#from dataclasses import dataclass
#import datetime
from collections import deque
from operator import itemgetter

# package imports
from pyweight.utils.sqlwrap.main import GeneralSQL
from pyweight.wcm.process.group.asset import AssetItemGroupGlobal, AssetItemGroupBasic
from pyweight.wcm.postprocess.project.group import WeightGroupReport, WeightGroupItemReport
#
from pyweight.database.utils.db_utils import MapGeneralSQL
from pyweight.database.utils.comms import (ProjectGlobalOut, ProjectPhaseOut,
                                           WeightGroupOut)
#from pyweight.database.db_read import WCDB_read
from pyweight.database.process.db_query import ReportQuery
from pyweight.utils.textio.print_tree import Tree

# ----------------------------------
#
class WeightGroup(MapGeneralSQL):
    """ """
    __slots__ = ['_url','_report']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
        self._report = WeightGroupReport(url=self._url)
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*'):
        """ """
        table = f"SELECT {item} FROM WeightGroup;"
        return self.pull(table, fetchall=True)
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int|str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return WeightGroupItem(number=number,
                                    url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        table = f"SELECT WeightGroup.number, WeightGroup.name,\
                           Project.name, Asset.name, AssetComponent.name,\
                           ProjectWeightBudget.name,\
                           WeightGroup.system\
                    FROM WeightGroup\
                    INNER JOIN Project ON Project.number = WeightGroup.project_number\
                    INNER JOIN Asset ON Asset.number = WeightGroup.asset_number\
                    INNER JOIN AssetComponent ON AssetComponent.number = WeightGroup.component_number\
                    INNER JOIN ProjectWeightBudget ON ProjectWeightBudget.number = WeightGroup.weight_budget_number;"
                    #
                    #AND Organization.number = {self._org_number} ;"
        data = self.pull(table, fetchall=True)
        #
        cols = ['number', 'name',  'project', 'asset', 'component',
                'weight_budget', 'system']
        return  self.db.DataFrame(data, columns=cols)
    #
    # -----------------------------------
    #
    def report(self, group:list|str):
        """ """
        return self._report(group)
#
# -----------------------------------
#
class AssetProjectGroup(GeneralSQL):
    __slots__ = ['_url', '_group_number', '_asset_push']

    def __init__(self, group_number:int,
                 project_number:int,
                 url: str):
        """
        """
        super().__init__(url=url)
        self._group_number = group_number
        self._project_number = project_number
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*'):
        """ """
        table = f"SELECT Asset.{item} \
                  FROM Asset \
                  INNER JOIN WeightGroup ON WeightGroup.asset_number = Asset.number\
                  AND WeightGroup.number = '{self._group_number}'; "
        data = self.pull(table, fetchall=True)
        return data
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int|str) -> AssetItemGroupBasic:
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return AssetItemGroupBasic(asset_number=number,
                                       group_number=self._group_number,
                                       url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    #
    def __setitem__(self, name: int | str,
                    values: tuple | list | dict) -> None:
        """
        values: [items, number_off, quantity, units_quantity,
                 net_allowance, originator, remarks, date]

        """
        try:
            idx = self._labels.index(name)
            raise IOError(f"Item {name} already exist")
        except ValueError:
            self._push_item(name, values=values)    
    #
    # ---------------------------------
    #
    def _get_df(self):
        """ """
        table = f"SELECT WeightGroup.number, WeightGroup.name,\
                           Project.name, Asset.name, AssetComponent.name,\
                           ProjectWeightBudget.name,\
                           WeightGroup.system\
                    FROM WeightGroup\
                    INNER JOIN Project ON Project.number = WeightGroup.project_number\
                    INNER JOIN Asset ON Asset.number = WeightGroup.asset_number\
                    INNER JOIN AssetComponent ON AssetComponent.number = WeightGroup.component_number\
                    INNER JOIN ProjectWeightBudget ON ProjectWeightBudget.number = WeightGroup.weight_budget_number\
                    AND WeightGroup.number = {self._group_number} ;"
        data = self.pull(table, fetchall=True)
        #
        cols = ['number', 'name',  'project', 'asset', 'component',
                'weight_budget', 'system']
        return  self.db.DataFrame(data, columns=cols)
    #
    # ---------------------------------
    #
    @property
    def tree(self):
        """ """
        1/0
    #
    # ---------------------------------
    #
#
# ----------------------------------
#
class AssetProjectGroupGlobal(AssetProjectGroup):
    __slots__ = ['_url', '_group_number',
                 '_project_number']

    def __init__(self,  group_number:int,
                 project_number:int,
                 url: str):
        """
        """
        super().__init__(group_number,
                         project_number=project_number,
                         url=url)
        #self._group_number = number
    #
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int|str) -> AssetItemGroupGlobal:
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return AssetItemGroupGlobal(asset_number=number,
                                        group_number=self._group_number,
                                        url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    #
    # ---------------------------------
    #
#
# -----------------------------------
# TODO: update sql queries
class WeightGroupItem(ReportQuery):
    __slots__ = ['_url', '_group_number',
                 '_report', 'asset'] # '_item',

    def __init__(self, group_number: int,
                 project_number:int,
                 url: str):
        """ """
        super().__init__(url=url)
        self._group_number = group_number
        self._project_number = project_number
        self.asset = AssetProjectGroup(group_number,
                                       project_number=project_number,
                                       url=url)
    #
    # ---------------------------------
    #
    def _pull_item(self, item: str = '*'):
        """
        [group_number, group_name, project, phase,
        asset, component, assembly,
        item, number_off, factor, originator, timestamp]
        """
        table = f"SELECT WeightGroup.number, WeightGroup.name,\
                         Project.name, ProjectPhase.name,\
                         Asset.name, AssetComponent.name, AssetAssembly.name,\
                         Item.name, WeightGroupItem.number_off, WeightGroupItem.factor,\
                         OrganizationStaff.name, WeightGroupItem.timestamp\
                    FROM WeightGroup\
                    INNER JOIN WeightGroupItem ON WeightGroupItem.group_number = WeightGroup.number\
                    INNER JOIN WeightGroupPhase ON WeightGroupPhase.group_number = WeightGroup.number\
                    INNER JOIN WeightGroupBreakdown ON WeightGroupBreakdown.group_number = WeightGroup.number\
                    INNER JOIN Project ON WeightGroup.project_number = Project.number\
                    INNER JOIN ProjectPhase ON WeightGroupPhase.phase_number = ProjectPhase.number\
                    INNER JOIN Item ON Item.number = WeightGroupItem.item_number\
                    INNER JOIN AssetAssembly ON Item.assembly_number = AssetAssembly.number\
                    INNER JOIN Asset ON Asset.number = WeightGroup.asset_number\
                    INNER JOIN AssetComponent ON AssetComponent.number = WeightGroupBreakdown.component_number\
                    INNER JOIN OrganizationStaff ON OrganizationStaff.number = WeightGroupItem.originator_number\
                    WHERE WeightGroup.number = {self._group_number};"
        # AND ItemStatus.flag_installed = 1 ;"
        #
        rows = self.pull(table, fetchall=True)
        return rows
    #
    def _pull_asset_group(self):
        """ """
        table = f"SELECT WeightGroup.number, WeightGroup.name,\
                         AssetComponent.number, \
                         WeightGroupBreakdown.level, \
                         WeightGroupBreakdown.group_predecessor\
                  FROM WeightGroup \
                     INNER JOIN WeightGroupBreakdown ON WeightGroupBreakdown.group_number = WeightGroup.number\
                     INNER JOIN AssetComponent ON AssetComponent.number = WeightGroupBreakdown.component_number\
                  WHERE WeightGroup.number = {self._group_number};"
        rows = self.pull(table, fetchall=True)
        return rows
    #
    def _pull_group(self):
        """ """
        #query2 = self._query_group()
        #query2['select'].extendleft([])
        #query2['inner'].extendleft(reversed([('WeightGroupPhase', 'WeightGroupPhase.group_number = WeightGroup.number'),
        #                                     ('WeightGroupBreakdown', 'WeightGroupBreakdown.group_number = WeightGroup.number')]))
        #table2 = self.builder.table(query2)
        #data = self.pull(table2, fetchall=True)
        #1 / 0
        #
        table = f"SELECT WeightGroup.number, WeightGroup.name,\
                         Project.name, \
                         ProjectPhase.name,\
                         Asset.name,\
                         AssetComponent.number, \
                         WeightGroupBreakdown.originator_number,\
                         WeightGroupBreakdown.level, \
                         WeightGroupBreakdown.group_predecessor,\
                         ProjectWeightBudget.number,\
                         WeightGroup.system, WeightGroup.description\
                  FROM WeightGroup \
                     INNER JOIN WeightGroupPhase ON WeightGroupPhase.group_number = WeightGroup.number\
                     INNER JOIN WeightGroupBreakdown ON WeightGroupBreakdown.group_number = WeightGroup.number\
                     INNER JOIN Project ON WeightGroup.project_number = Project.number\
                     INNER JOIN ProjectPhase ON WeightGroupPhase.phase_number = ProjectPhase.number\
                     INNER JOIN Asset ON Asset.number = WeightGroup.asset_number\
                     INNER JOIN AssetComponent ON AssetComponent.number = WeightGroupBreakdown.component_number\
                     INNER JOIN ProjectWeightBudget ON ProjectWeightBudget.number = WeightGroup.weight_budget_number\
                  WHERE WeightGroup.number = {self._group_number};"
        row = self.pull(table, fetchall=False)
        project = self.project
        phase = self.phase
        asset = self.asset[row[4]]._asset()
        #
        #
        rows = self._pull_asset_group()
        component_items = []
        for item in rows:
            component_items.append(self._pull_component(item[2]))
        #
        #return WeightGroupOut._make(rows)
        return WeightGroupOut(
                              number=row[0],
                              name=row[1],
                              project= project,
                              phase= phase,
                              asset=asset,
                              component=component_items,
                              ranking=row[-5],
                              dependency=row[-4],
                              budget_weight=row[-3], # TODO: tuple
                              system=row[-2],
                              description=row[-1],
                              originator=row[6], #TODO:
        )
    #
    def _pull_level(self, number: int, item :str ='*'):
        """"""
        table = f"SELECT {item} FROM WeightGroupBreakdown\
                    WHERE group_number = {number} ;"
        items = self.pull(table, fetchall=False)
        return items
    #
    # ---------------------------------
    #
    @property
    def project(self):
        """ """
        table = f"SELECT Project.* \
                  FROM WeightGroup,  Project\
                  WHERE WeightGroup.number = '{self._group_number}'\
                  AND Project.number = WeightGroup.project_number;"

        data = self.pull(table, fetchall=False)
        #
        table = f"SELECT name FROM OrganizationStaff WHERE number = {data[2]};"
        owner = self.pull(table, fetchall=False)
        #
        return ProjectGlobalOut(number=data[0],
                                name=data[1],
                                phase=self.phase,
                                owner=owner,
                                timestamp=data[-2],
                                description=data[-1])
    #
    @property
    def phase(self):
        """Project phase"""
        table = f"SELECT ProjectPhase.*, Project.name \
                  FROM WeightGroup, WeightGroupPhase, Project, ProjectPhase\
                  WHERE WeightGroup.number = '{self._group_number}'\
                  AND WeightGroup.number = WeightGroupPhase.group_number\
                  AND Project.number = WeightGroup.project_number\
                  AND WeightGroupPhase.phase_number = ProjectPhase.number;"

        data = self.pull(table, fetchall=False)
        return ProjectPhaseOut(number=data[0],
                               name=data[1],
                               project=data[-1],
                               ranking=data[3],
                               factor=data[4],
                               installed_flag=data[5],
                               description=data[6],
                               )
    #
    @property
    def level(self):
        """ """
        level = self._pull_level(number=self._group_number,
                                item='level')
        return level[0]
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """        
        #
        #data2 = self._query()
        data2 = self._pull_item()
        cols = ['number', 'name', 'project', 'phase',
                'asset', 'component', 'assembly',
                'item', 'number_off', 'factor', 'originator', 'timestamp']
        #
        # [group_name, asset, phase, item, number_off, factor, originator, timestamp]
        # cols = ['number', 'name', 'project', 'discipline', 'status',
        #        'item', 'zone', 'component', 'asset', 'organization',
        #        'number_off', 'factor', 'originator', 'document' 'timestamp']
        #       
        #
        return self.db.DataFrame(data, columns=cols)
    #
    # -----------------------------------
    #
    def report(self, installed: bool = False):
        """ """
        return WeightGroupItemReport(number=self._group_number,
                                     project_number=self._project_number,
                                     url=self._url,
                                     installed=installed)
    #
    # -----------------------------------
    #
    @property
    def tree(self):
        """ """
        table = {'select': deque(['Project.name', 'OrganizationStaff.name',
                                   'WeightGroup.name', 'WeightGroup.number',
                                   'WeightGroupBreakdown.level',
                                   'ProjectPhase.name',
                                   'Asset.name', 'AssetComponent.name',
                                   'Project.description', 'Project.timestamp',
                                   'WeightGroupBreakdown.group_predecessor']),
                 'case': deque([]),
                 'from': deque(['Project']),
                 'inner': deque([('OrganizationStaff', 'OrganizationStaff.number = Project.owner_number'),
                                 ('WeightGroup', 'WeightGroup.project_number = Project.number'),
                                 ('Asset', 'Asset.number = WeightGroup.asset_number'),
                                 ('WeightGroupBreakdown', 'WeightGroupBreakdown.group_number = WeightGroup.number'),
                                 ('AssetComponent', 'AssetComponent.number = WeightGroupBreakdown.component_number'),
                                 ('WeightGroupPhase', 'WeightGroupPhase.group_number = WeightGroup.number'),
                                 ('ProjectPhase', 'ProjectPhase.project_number = Project.number')]),
                 'where': deque(['WeightGroupPhase.phase_number = ProjectPhase.number']),
                 'and_where': deque([f"Project.number = {self._project_number}"]),
                                     #f"WeightGroup.number = {self._group_number}"]),
                 'group_by': deque([]),
                 'order': deque([]),
                 }
        table2 = self.builder.table(table)
        data = self.pull(table2, fetchall=True)
        data = [[*item[:-1], 0] if item[-1] is None else item
                 for item in data ]

        data = sorted(data, key=itemgetter(-1))

        #data2 = [item for item in data
        #          if item[3] == self._group_number]
        data3 = [item for item in data
                 if item[-1] == self._group_number]
        #
        data4 = []
        for item3 in data3:
            flag = item3[3]
            for item in data:
                if item[-1] == flag:
                    data4.append(item)
                    flag = item[3]
        # update data
        data3.extend(data4)
        #
        flag = self._group_number
        data2 = []
        for item in reversed(data):
            if item[3] == flag:
                data2.append(item)
                flag = item[-1]
        #
        data2.extend(data3)
        data = sorted(data2, key=itemgetter(-1))
        #
        groups = self._groups()
        data = [[*item[:-1], groups[item[-1]]] if item[-1]
                else [*item[:-1], '--']
                for item in data]
        #
        data = list(map(list, zip(*data)))
        cols =['project', 'owner', 'group', 'group_number',
               'level', 'phase',
               'asset', 'component', 'description', 'date',
               'group_predecessor']
        data = {item: data[x] for x, item in enumerate(cols)}
        #
        df = self.db.DataFrame(data, columns=cols)
        #
        test = Tree()
        return test.group(df, self._url)
        
    #
    # ---------------------------------
    #     
#
#
# -----------------------------------
#
#
# -----------------------------------
#
#
