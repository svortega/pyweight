# Copyright (c) 2020 pyweight
#
# Python stdlib imports
from __future__ import annotations
#from collections import defaultdict
#from dataclasses import dataclass
#from typing import NamedTuple
#from itertools import groupby
from collections import deque
import datetime
#from functools import reduce

# package imports
from pyweight.database.utils.db_utils import MapGeneralSQL

from pyweight.utils.sqlwrap.main import SQLdb, GeneralSQL
from pyweight.utils.textio.main import find_keyword
from pyweight.utils.textio.print_tree import Tree

from pyweight.wcm.process.project.phase import Phase, PhaseGlobal
from pyweight.wcm.process.project.weightbudget import WeightBudget, WeightBudgetGlobal
from pyweight.wcm.process.group.main import WeightGroupProject, ProjectGroupGlobal
from pyweight.wcm.process.asset.main import AssetProject

from pyweight.wcm.postprocess.project.main import ProjectReport, ProjectItemReport


from pyweight.alm.process.organization import OrganizationProject




#
# ----------------------------------
#
class Project:
    __slots__ = ['_url']

    def __init__(self, url: str):
        """
        """
        self._url = url
    #
    def new(self):
        """ """
        return ProjectGlobal(url=self._url)
    #
    def open(self):
        """ """
        return ProjectOpen(url=self._url)
#
# ----------------------------------
#
class ProjectOpen(MapGeneralSQL):
    """ Project Basic"""
    __slots__ = ['_url']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
        #self
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*'):
        """ """
        table = f"SELECT Project.{item} FROM Project ;"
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
            return ProjectItem(number, url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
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
    # ---------------------------------
    #
    def _pull_df(self):
        """ """
        query2 = self._query()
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
    def _get_df(self) -> dict:
        """
        """
        df = self._pull_df()
        return df
    #
    @property
    def df(self):
        """
        """
        df = self._get_df()
        return df.to_native()
    #
    # ---------------------------------
    #
    def report(self):
        """ """
        return ProjectReport(url=self._url)
                             #installed=installed)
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
#
class ProjectItem(SQLdb):
    __slots__ = ['_url', '_project',
                 '_project_number', '_facility']

    def __init__(self, project_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._project_number = project_number
        self._facility = AssetProject(project_number=project_number,
                                      url=url)
    #
    # -----------------------------------
    #
    #
    def facility(self, items: list|tuple|dict|None = None):
        """ """
        return self._facility
    
    def asset(self, items: list|tuple|dict|None = None):
        """ """
        return self.facility(items)  
    #    
    #@property
    def phase(self, items: list|tuple|dict|None = None):
        """ """
        return Phase(project_number=self._project_number,
                     url=self._url)
    #
    #@property
    def weight(self, items: list|tuple|dict|None = None):
        """ """
        return ProjectWeight(project_number=self._project_number,
                             url=self._url)
    #
    #@property
    def weight_budget(self, items: list|tuple|dict|None = None):
        """ """
        return WeightBudget(project_number=self._project_number,
                            url=self._url)
    #
    #@property
    def weight_group(self, items: list|tuple|dict|None = None):
        """ """
        return WeightGroupProject(project_number=self._project_number,
                                  url=self._url)
    #
    # -----------------------------------
    #
    def _pull_item(self, item: str = '*'):
        """
        """
        table = f"SELECT {item} FROM  Project\
                    WHERE number = {self._project_number} ;"
        rows = self.pull(table, fetchall=True)
        return rows
    #
    # -----------------------------------
    #
    def report(self, installed: bool = False):
        """ """
        return ProjectItemReport(number=self._project_number,
                                 url=self._url,
                                 installed=installed)

        #WeightGroupReport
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
    # ---------------------------------
    #    
    #
    def _pull_df(self):
        """ """
        #table = f"SELECT Project.name, OrganizationStaff.name,\
        #                WeightGroup.name, ProjectPhase.name,\
        #                Asset.name, AssetComponent.name, \
        #                Project.description, Project.timestamp \
        #          FROM Project \
        #            INNER JOIN OrganizationStaff ON OrganizationStaff.number = Project.owner_number\
        #            INNER JOIN WeightGroup ON WeightGroup.project_number = Project.number\
        #            INNER JOIN Asset ON Asset.number = WeightGroup.asset_number\
        #            INNER JOIN WeightGroupBreakdown ON WeightGroupBreakdown.group_number = WeightGroup.number\
        #            INNER JOIN AssetComponent ON AssetComponent.number = WeightGroupBreakdown.component_number\
        #            INNER JOIN WeightGroupPhase ON WeightGroupPhase.group_number = WeightGroup.number\
        #            INNER JOIN ProjectPhase ON ProjectPhase.project_number = Project.number\
        #            WHERE Project.number = {self._project_number}\
        #            AND WeightGroupPhase.phase_number = ProjectPhase.number;"
        #
        #data = self.pull(table, fetchall=True)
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
        #data = list(map(list, zip(*data)))
        #cols =['project', 'owner', 'group', 'phase',
        #       'asset', 'component', 'description', 'date']
        #data = {item: data[x] for x, item in enumerate(cols)}
        #
        data = list(map(list, zip(*data)))
        cols =['project', 'owner', 'group', 'level',
               'phase',
               'asset', 'component', 'description', 'date',
               'group_predecessor']
        data = {item: data[x] for x, item in enumerate(cols)}        
        return self.db.DataFrame(data)
    #
    def _get_df(self):
        """ """
        df = self._pull_df()
        #data = list(map(list, zip(*data)))
        #
        #cols =['project', 'owner', 'group', 'phase',
        #       'asset', 'component', 'description', 'date']
        #data = {item: data[x] for x, item in enumerate(cols)}
        return df
    #
    # -----------------------------------
    #
    @property
    def tree(self):
        """ """
        df = self._get_df()
        test = Tree()
        return test.group(df, self._url)
#
class ProjectWeight:
    __slots__ = [ '_url', '_project_number',
                  '_project', 'group', 'budget']

    def __init__(self, project_number: int, url: str):
        """
        """
        self._project_number = project_number
        self.group = WeightGroupProject(project_number, url=url)
        self.budget = WeightBudget(project_number, url=url)
#
#
# ----------------------------------
#
class ProjectGlobal(ProjectOpen):
    """ Project Global"""
    __slots__ = ['_url']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
    #
    # ---------------------------------
    #
    def _item_push(self, name: str, values: dict):
        """ """
        date = datetime.datetime.now().isoformat()
        newval= {'name': name, 'timestamp': date,
                 'document_number':None}
        #
        for key, item in values.items():
            try:
                keyword = self._project_keywords(key)
            except OSError:
                continue
            #
            match keyword:
                case'name':
                    newval['name'] = item
                case'description':
                    newval['description'] = item
                case'owner':
                    newval['owner_number'] = item.number
                case'originator':
                    newval['originator_number'] = item.number                
                case'timestamp':
                    newval['timestamp'] = item
       #
        for key, item in values.items():
            try:
                keyword = self._project_keywords(key)
            except OSError:
                    continue
            #
            match keyword:
                case 'documents':
                    # push document items
                    number = self.push_document(name=name,
                                                originator_number=newval['originator_number'],
                                                items=item)
                    newval['document_number'] = number
        #
        cols = list(newval.keys())
        colvalues = list(newval.values())
        self._push_data(table='Project', cols=cols, values=colvalues)
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int|str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return ProjectItemGlobal(number, url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')    
    #
    def __setitem__(self, name: int|str,
                    values: tuple|list|dict|int|str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise IOError(f"Item {name} already exist")
        except ValueError:
            self._item_push(name=name, values=values)
    #
    # ---------------------------------
    #
    @staticmethod
    def _project_keywords(word_in: str):
        """
        """
        key = {"name": r"\b(name|id)\b",
               "owner": r"\b(owner)\b",
               "originator": r"\b(originator(s)?|user|staff|resource)\b",
               "description": r"\b(description)\b",
               "documents": r"\b(d(ocument(s)?)?|drawing(s)?|background)\b",
               "timestamp": r"\b(timestamp|date)\b", }
        match = find_keyword(word_in, key)
        return match
#
class ProjectItemGlobal(SQLdb):
    __slots__ = ['_url', '_db_name', '_project',
                 '_number', '_facility', '_organization']
    
    def __init__(self, project_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._number = project_number
        self._facility = AssetProject(project_number,
                                  url=url)
        #
        self._organization= OrganizationProject(project_number,
                                                url=url)
    #
    # -----------------------------------
    #
    def _pull_item(self, item: str = '*'):
        """
        """
        table = f"SELECT {item} FROM  Project\
                    WHERE number = {self._number} ;"
        rows = self.pull(table, fetchall=True)
        return rows
    #
    #def setup(self):
    #    """ """
    #    return ProjectSetup(project_number=self._number,
    #                        url=self._url)
    #
    # -----------------------------------
    #
    #
    def facility(self, items: list|tuple|dict|None = None):
        """ """
        return self._facility
    
    def asset(self, items: list|tuple|dict|None = None):
        """ """
        return self.facility(items)
    
    def asset(self, items: list|tuple|dict|None = None):
        """ """
        return self.facility(items)
    #
    #@property
    def organization(self, items: list|tuple|dict|None = None):
        """ """
        return self._organization
    #
    #@property
    def phase(self, items: list|tuple|dict|None = None):
        """ """
        return PhaseGlobal(project_number=self._number,
                           url=self._url)
    #
    #@property
    def weight(self, items: list|tuple|dict|None = None):
        """ """
        return ProjectWeightGlobal(project_number=self._number,
                                   url=self._url)
    #
    #@property
    def weight_budget(self, items: list|tuple|dict|None = None):
        """ """
        return WeightBudgetGlobal(project_number=self._number,
                                  url=self._url)
    #
    #@property
    def weight_group(self, items: list|tuple|dict|None = None):
        """ """
        return ProjectGroupGlobal(project_number=self._number,
                                  url=self._url)
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        data = self._pull_item()
        cols = ['number', 'name',  'owner','timestamp', 'description']
        return  self.db.DataFrame(data, columns=cols)
    #
    # -----------------------------------
#
#
class ProjectWeightGlobal:
    __slots__ = [ '_url', '_project_number',
                  '_project', 'group', 'budget']

    def __init__(self, project_number: int, url: str):
        """
        """
        self._project_number = project_number
        self.group = ProjectGroupGlobal(project_number, url=url)
        self.budget = WeightBudgetGlobal(project_number, url=url)
    #
    #
    # ---------------------------------
    #
    #@property
    #def group(self):
    #    """ """
    #    return self._group
    #
    # ---------------------------------
#
# ----------------------------------
#
class ProjectSetup(SQLdb):
    __slots__ = ['_url', '_project_number',
                 '_phase', '_budget']
    
    def __init__(self, project_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._project_number = project_number
        self._phase = Phase(project_number, url=url)
        self._budget = WeightBudget(project_number, url=url)
    #
    # ---------------------------------
    #
    @property
    def phase(self):
        """ """
        return self._phase
    #
    @property
    def weight_budget(self):
        """ """
        return self._budget
#
# ----------------------------------
#
class ProjectAsset(GeneralSQL):
    __slots__ = ['_url', '_asset_number']
    
    def __init__(self, asset_number:int, url: str):
        """
        """
        super().__init__(url=url)
        self._asset_number = asset_number
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*'):
        """ """
        table = f"SELECT Project.{item} \
                    FROM  Project, ProjectPhase, Facility\
                    WHERE ProjectPhase.project_number = Project.number \
                    AND ProjectPhase.facility_number = Facility.number \
                    AND Facility.number  = '{self._asset_number}' "

        return self.pull(table, fetchall=True)
    #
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
            return ProjectItem(project_number=number,
                               asset_number=self._asset_number, 
                               url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
#
class ProjectAssembly(GeneralSQL):
    __slots__ = ['_url', '_zone_number']

    def __init__(self, assembly_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._zone_number = assembly_number

    #
    # ---------------------------------
    #
    def _pull_local(self, item: str = '*'):
        """ """
        table = f"SELECT \
                        Project.{item} \
                    FROM  Project, ProjectPhase, Assembly, Component \
                    WHERE \
                        ProjectPhase.project_number = Project.number \
                        AND ProjectPhase.component_number = Component.number \
                        AND Assembly.component_number = Component.number \
                        AND Assembly.number  = '{self._zone_number}' ;"
        return self.pull(table, fetchall=True)
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return ProjectItem(project_number=number,
                               assembly_number=self._zone_number,
                               url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
#
# ----------------------------------

