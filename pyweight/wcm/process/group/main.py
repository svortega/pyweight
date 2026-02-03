# Copyright (c) 2020 pyweight
#
# Python stdlib imports
from __future__ import annotations
#from typing import NamedTuple
#from dataclasses import dataclass
from collections import deque
import datetime

# package imports
from pyweight.database.utils.db_utils import PushGeneral
#from pyweight.utils.dfwrap.main import DBframework
from pyweight.utils.sqlwrap.main import GeneralSQL #SQLdb, 
from pyweight.utils.textio.main import find_keyword
#from pyweight.postprocess.main import WeightGroupReport
from pyweight.wcm.process.group.item import WeightGroupItem #, AssetProjectGroupGlobal
from pyweight.database.utils.comms import ProjectGlobalOut, ProjectPhaseOut

from pyweight.wcm.postprocess.project.group import WeightGroupReport
from pyweight.utils.textio.print_tree import Tree


# -----------------------------------
#
class WeightGroupProject(GeneralSQL):
    __slots__ = ['_project_number', '_group',
                 '_weight_item', '_url', '_group_item']

    def __init__(self, project_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._project_number = project_number
    #
    # ---------------------------------
    #
    def _pull_local(self, item: str = '*'):
        """ """
        table = f"SELECT {item} FROM WeightGroup\
                    WHERE project_number = {self._project_number} ;"
        items = self.pull(table, fetchall=True)
        return items

    #
    def _pull_phase(self, name: str, item: str = '*') -> list | tuple:
        """ """
        # FIXME: maybe duplicated name or change Organization
        table = f"SELECT {item} FROM ProjectPhase \
                  WHERE name = '{name}' \
                  AND project_number = '{self._project_number}' ;"
        number = self.pull(table)
        return number
    #  
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return WeightGroupItem(group_number=number,
                                   project_number=self._project_number,
                                   url=self._url)
        except ValueError:
            raise IndexError(f' Weight Item {name} not valid')

    #
    # ---------------------------------
    #
    def report(self, installed: bool = False):
        """ """
        return WeightGroupReport(project_number=self._project_number,
                                 url=self._url,
                                 installed=installed)
    #
    # ---------------------------------
    #
    #
    #def plot(self):
    #    """
    #    """
    #    pv.global_theme.color_cycler = 'default'
    #    pl = pv.Plotter()
    #    for idx, item in enumerate(self._items):
    #        pl.add_mesh(item.get_mesh(),
    #                    label=item.name,
    #                    opacity=0.5)
    #    #
    #    pl.show_axes()
    #    pl.show()
    #
    def plot(self):
        """
        """
        pv.global_theme.color_cycler = 'default'
        pl = pv.Plotter()
        for idx, item in enumerate(self._items):
            pl.add_mesh(item.get_mesh(),
                        label=item.name,
                        opacity=0.5)
        #
        pl.show_axes()
        pl.show()
    #
    # -----------------------------------
    #
    def _query(self) -> dict:
        """ """
        table = {'select': deque(['Project.name', 'OrganizationStaff.name',
                                   'WeightGroup.name', 'WeightGroupBreakdown.level', 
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
                 'and_where': deque([]),
                 'group_by': deque([]),
                 'order': deque([]),
                 }
        return table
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
    def _pull_df(self):
        """ """
        #table = f"SELECT WeightGroup.name, Project.name, OrganizationStaff.name,\
        #                ProjectPhase.name,\
        #                Asset.name, AssetComponent.name, \
        #                WeightGroup.description \
        #            FROM WeightGroup \
        #                INNER JOIN Project ON Project.number = WeightGroup.project_number\
        #                INNER JOIN OrganizationStaff ON OrganizationStaff.number = Project.owner_number\
        #                INNER JOIN Asset ON Asset.number = WeightGroup.asset_number\
        #                INNER JOIN WeightGroupBreakdown ON WeightGroupBreakdown.group_number = WeightGroup.number\
        #                INNER JOIN AssetComponent ON AssetComponent.number = WeightGroupBreakdown.component_number\
        #                INNER JOIN WeightGroupPhase ON WeightGroupPhase.group_number = WeightGroup.number\
        #                INNER JOIN ProjectPhase ON ProjectPhase.project_number = Project.number\
        #            WHERE Project.number = {self._project_number} \
        #            AND WeightGroupPhase.phase_number = ProjectPhase.number;"
        #
        #data = self.pull(table, fetchall=True)
        #return data
        #
        query2 = self._query()
        query2['and_where'].extend([f"Project.number = {self._project_number}"])
        table2 = self.builder.table(query2)
        data = self.pull(table2, fetchall=True)
        #
        groups = self._groups()
        data = [[*item[:-1], groups[item[-1]]] if item[-1]
                else [*item[:-1], '--']
                for item in data]        
        #
        data = list(map(list, zip(*data)))
        cols =['project', 'owner', 'group', 'level',
               'phase',
               'asset', 'component', 'description', 'date',
               'group_predecessor']
        data = {item: data[x] for x, item in enumerate(cols)}
        return self.db.DataFrame(data)
    #
    #
    def _get_df(self):
        """ """        
        #
        df = self._pull_df()
        #data = list(map(list, zip(*data)))
        #
        #cols =['group', 'project', 'owner',  'phase',
        #       'asset', 'component', 'description']
        #data = {item: data[x] for x, item in enumerate(cols)}
        #return self.db.DataFrame(data)
        return df
    #
    # -----------------------------------
    #
    # ---------------------------------
    #
    @property
    def tree(self):
        """ """
        df = self._get_df()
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
class ProjectGroupGlobal(WeightGroupProject):
    __slots__ = ['_project_number', '_group',
                 '_weight_item', '_url', '_group_item',
                 '_predecessor']

    def __init__(self, project_number: int, url: str):
        """
        """
        super().__init__(project_number, url=url)
        self._predecessor: WeightGroupProjectItem | None=None
    #
    # ---------------------------------
    # Subgroup process
    def __call__(self, predecessor:WeightGroupProjectItem):
        """ """
        self._predecessor = predecessor
        return self
    #
    #
    # ---------------------------------
    #
    def _push_item(self, name: str, values: dict | list):
        """ """
        # Setup main weight group
        #
        date = datetime.datetime.now().isoformat()
        newval = {'name': name, 'system': 'global',
                  'project_number': self._project_number,
                  'weight_budget_number': None, 'timestamp': date,}
        if self._predecessor:
            group = self._predecessor._pull_group()
            newval['asset_number'] = group.asset.number
            #newval['component_number'] = group.component.number
            component_items = [step.number for step in group.component]
            newval['weight_budget_number'] = group.budget_weight
            newval['system'] = group.system
            #1/0
        #
        for key, item in values.items():
            try:
                keyword = self._group_keywords(key)
            except OSError:
                continue
            #
            match keyword:
                case 'name':
                    newval['name'] = item
                case 'system':
                    newval['system'] = self._group_system(item)
                case 'component':
                    component_items = []
                    asset_items = []
                    if isinstance(item, list|tuple):
                        for step in item:
                            component_items.append(step._component_number)
                            asset_items.append(step.asset.number)
                    else:
                        component_items.append(item._component_number)
                        asset_items.append(item.asset.number)
                    #
                    if all(asset_items):
                        #newval['component_number'] = component_items
                        newval['asset_number'] = asset_items[0]
                    else:
                        IOError(f'Groups must be in the same asset {asset_items}')
                case 'weight_budget':
                    newval['weight_budget_number'] = item.number
                case 'description':
                    newval['description'] = item
                case 'originator':
                    newval['originator_number'] = item.number
                case 'timestamp':
                    newval['timestamp'] = item                
        #
        cols = list(newval.keys())
        col_values = list(newval.values())
        group_number = self._push_data(table='WeightGroup',
                                       cols=cols, values=col_values)
        #
        # Setup Group Breakdown
        #
        newval = {'group_number': group_number,
                  'timestamp': date,
                  'level': 1, 'active': 1,
                  'component_number':None}
        if self._predecessor:
            newval['originator_number'] = group.originator
            newval['level'] = self._predecessor.level + 1 #self._level
            newval['group_predecessor'] = group.number
        #
        for key, item in values.items():
            try:
                keyword = self._group_keywords(key)
            except OSError:
                continue
            #
            match keyword:
                case 'level':
                    newval['level'] = item
                case 'status':
                    newval['active'] = item
                case 'group_predecessor':
                    newval['group_predecessor'] = item
                case 'originator':
                    newval['originator_number'] = item.number
                case 'timestamp':
                    newval['timestamp'] = item
        #
        for component in component_items:
            newval['component_number'] = component
            cols = list(newval.keys())
            col_values = list(newval.values())
            self._push_data(table='WeightGroupBreakdown', cols=cols, values=col_values)
        #
        # Setup Phase data
        #
        newval = {'group_number': group_number,
                  'timestamp': date}
        if self._predecessor:
            newval['phase_number'] = group.phase.number
            newval['originator_number'] = group.originator
            
        for key, item in values.items():
            try:
                keyword = self._group_keywords(key)
            except OSError:
                continue
            #
            match keyword:
                case 'originator':
                    newval['originator_number'] = item.number
                case 'phase':
                    try:
                        newval['phase_number'] = item.number
                    except AttributeError:
                        if isinstance(item, str):
                            number = self._pull_phase(item)
                            newval['phase_number'] = number[0]
                        else:
                            raise IOError(f"item format {item} not valid")
                case 'timestamp':
                    newval['timestamp'] = item
        #
        cols = list(newval.keys())
        col_values = list(newval.values())
        self._push_data(table='WeightGroupPhase', cols=cols, values=col_values)
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return WeightGroupProjectItem(group_number=number,
                                          project_number=self._project_number,
                                          url=self._url)
        except ValueError:
            raise IndexError(f' Weight Item {name} not valid')    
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
    @staticmethod
    def _group_keywords(word_in: str):
        """
        """
        key = {"name": r"\b(name|id)\b",
               "status": r"\b(flag(_|-|\s*)?(active|status))\b",
               "group_predecessor": r"\b(group(_|-|\s*)?dependency|predecessor)\b",
               "phase": r"\b(phase)\b",
               "weight_budget": r"\b(weight(_|-|\s*)?budget)\b",
               "system": r"\b(system|type)\b",
               "component": r"\b(component)\b",
               "level": r"\b(ranking|level)\b",
               "factor": r"\b(factor)\b",
               "description": r"\b(description)\b",
               "timestamp": r"\b(timestamp|date)\b",
               "originator": r"\b(originator(s)?|user|staff)\b", }
        match = find_keyword(word_in, key)
        return match

    #
    @staticmethod
    def _group_system(word_in: str):
        """ """
        key = {"global": r"\b(global)\b",
               "local": r"\b(local)\b", }
        match = find_keyword(word_in, key)
        return match
#
# -----------------------------------
#
#
class WeightGroupPush(PushGeneral):
    __slots__ = ['_url', '_project_number',
                 '_group_number']

    def __init__(self, group_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._group_number = group_number
        #self._project_number = project_number
    #
    # -----------------------------------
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
    # ---------------------------------
    #
    def _push_item(self, name:str|None, values: dict):
        """ """
        newval = self.update(name, values)
        newval.update({'group_number': self._group_number,
                       'number_off': 1, 'factor': 1.0,
                       'active': 1,
                       })
        #
        for key, item in values.items():
            try:
                keyword = self._item_keywords(key)
            except OSError:
                continue
            #
            match keyword:
                case 'item':
                    newval['item_number'] = item.number
                    name = item.name
                    # phase = self.phase
                    project = self.project
                    #project = self._pull_project()
                    item.installed = project
                    # newval['component_number'] =  component.number
                case'sub_level':
                    1 / 0
                    newval['sub_level'] = item
                # case'discipline':
                #    newval['discipline_number'] = item.number
                #case 'originator':
                #    newval['originator_number'] = item.number
                #    originator = item.name
        #
        # second pass
        #for key, item in values.items():
        #    try:
        #        keyword = self._item_keywords(key)
        #    except OSError:
        #        continue
        #    #
        #    match keyword:
                case 'factor':
                    newval['factor'] = item
                case 'active':
                    newval['active'] = item                
                case 'number_off':
                    newval['number_off'] = item
                #case 'documents':
                #    # newval['document'] = item
                #    number = self.push_document(name=name,
                #                                originator=originator,
                #                                items=item)
                #    newval['document_number'] = number
                #case 'timestamp':
                #    newval['timestamp'] = item
        #
        newval.pop('name')
        cols = list(newval.keys())
        col_values = list(newval.values())
        number = self._push_data(table='WeightGroupItem',
                                 cols=cols, values=col_values)
        return number
    #
    # ---------------------------------
    #
    @staticmethod
    def _item_keywords(word_in: str):
        """
        """
        key = {"item": r"\b(item|weight)\b",
               "status": r"\b(status)\b",
               "discipline": r"\b(discipline)\b",
               "factor": r"\b(factor)\b",
               "sub_level": r"\b((sub(_|-|\s*)?)?(group|level))\b",
               "number_off": r"\b(number(_|-|\s*)?off)\b",
               "documents": r"\b(d(ocument(s)?)?|drawing(s)?|background)\b",
               "originator": r"\b(originator(s)?|user|staff)\b",
               "timestamp": r"\b(timestamp|date)\b",
               "active": r"\b(active)\b",}
        match = find_keyword(word_in, key)
        return match    
#
#
class WeightGroupProjectItem(WeightGroupItem):
    __slots__ = ['_url', '_group_number', '_project_number',
                 '_report', '_asset', '_sub_group']

    def __init__(self, group_number: int,
                 project_number:int,
                 url: str):
        """ """
        super().__init__(group_number=group_number,
                         project_number=project_number, 
                         url=url)
        #
        self._sub_group = ProjectGroupGlobal(project_number=project_number,
                                             url=url)
        #
        self._push_item = WeightGroupPush(group_number=group_number,
                                          #project_number=project_number,
                                          url=url)        
    #
    # ---------------------------------
    # 
    #
    # ---------------------------------
    #
    @property
    def item(self):
        """ """
        1/0
        #return self._item

    #
    @item.setter
    def item(self, values: dict):
        """ """
        self._push_item(name=None, values=values)

    #
    #
    # ---------------------------------
    #
    #@property
    def sub_group(self):
        """ """
        return self._sub_group(predecessor=self)
    #
    #
    # ---------------------------------
    #
    def _push_itemX(self, values: dict | list):
        """ """
        date = datetime.datetime.now().isoformat()
        newval = {'group_number': self._group_number,
                  'timestamp': date,
                  'number_off': 1, 'factor': 1.0,
                  'active': 1,}
        #
        for key, item in values.items():
            try:
                keyword = self._item_keywords(key)
            except OSError:
                continue
            #
            match keyword:
                case 'item':
                    newval['item_number'] = item.number
                    name = item.name
                    # phase = self.phase
                    project = self.project
                    item.installed = project
                    # newval['component_number'] =  component.number
                case'sub_level':
                    1 / 0
                    newval['sub_level'] = item
                # case'discipline':
                #    newval['discipline_number'] = item.number
                case 'originator':
                    newval['originator_number'] = item.number
                    originator = item.name
        #
        # second pass
        for key, item in values.items():
            try:
                keyword = self._item_keywords(key)
            except OSError:
                continue
            #
            match keyword:
                case 'factor':
                    newval['factor'] = item
                case 'active':
                    newval['active'] = item                
                case 'number_off':
                    newval['number_off'] = item
                case 'documents':
                    # newval['document'] = item
                    number = self.push_document(name=name,
                                                originator=originator,
                                                items=item)
                    newval['document_number'] = number
                case 'timestamp':
                    newval['timestamp'] = item
        #
        cols = list(newval.keys())
        col_values = list(newval.values())
        self._push_data(table='WeightGroupItem', cols=cols, values=col_values)
    #
    # ---------------------------------
    #
    @staticmethod
    def _item_keywords(word_in: str):
        """
        """
        key = {"item": r"\b(item|weight)\b",
               "status": r"\b(status)\b",
               "discipline": r"\b(discipline)\b",
               "factor": r"\b(factor)\b",
               "sub_level": r"\b((sub(_|-|\s*)?)?(group|level))\b",
               "number_off": r"\b(number(_|-|\s*)?off)\b",
               "documents": r"\b(d(ocument(s)?)?|drawing(s)?|background)\b",
               "originator": r"\b(originator(s)?|user|staff)\b",
               "timestamp": r"\b(timestamp|date)\b",
               "active": r"\b(active)\b",}
        match = find_keyword(word_in, key)
        return match
#
#
#
# -----------------------------------
#