# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
#from collections.abc import Mapping
#from dataclasses import dataclass
#from typing import NamedTuple
import datetime
from collections import deque

# package imports
# Process
from pyweight.alm.process.asset.assembly import (AssemblyComponent, #ZoneProjectALM,
                                                 AssemblyOrgBasicALM)
# Utils
from pyweight.utils.sqlwrap.main import GeneralSQL
from pyweight.utils.textio.main import find_keyword
from pyweight.utils.textio.print_tree import Tree
# database
from pyweight.database.utils.db_utils import PushGeneral
from pyweight.database.process.db_read import WCDB_read
#
from pyweight.wcm.postprocess.asset import (ComponentCurrentReport,
                                            ComponentCurrentItemReport)
                                            #ComponentItemReportProject)



#
# -----------------------------------
#
#
class ComponentAssetItemBasic(GeneralSQL):
    __slots__ = ['_url', '_asset_number', '_comp_push']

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
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return ComponentItemOrgBasic(number, url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    #
    # -----------------------------------
    #
    def _pull_df(self):
        """ """
        table = f"SELECT AssetComponent.number,  AssetComponent.name,\
                    Organization.name, Asset.name,\
                    AssetComponent.design, AssetComponent.build_year,\
                    AssetComponent.fabrication_yard, OrganizationStaff.name, \
                    AssetComponent.timestamp, AssetComponent.description\
                    FROM AssetComponent\
                    INNER JOIN Asset ON Asset.number = AssetComponent.asset_number\
                    INNER JOIN AssetOrganization ON Asset.number = AssetOrganization.asset_number\
                    INNER JOIN Organization ON Organization.number = AssetOrganization.organization_number\
                    INNER JOIN OrganizationStaff ON OrganizationStaff.number = Asset.originator_number\
                    AND Asset.number = {self._asset_number};"
        data = self.pull(table, fetchall=True)
        return data
    #
    def _get_df(self):
        """ """
        data = self._pull_df()
        cols = ['number', 'name',  'organization', 'asset',
                'design', 'build_year', 'fabrication_yard',
                'originator' ,'timestamp', 'description']
        return  self.db.DataFrame(data, columns=cols)
    #
    # ---------------------------------
    #
    def report(self):
        """ """
        return ComponentCurrentReport(asset_number=self._asset_number,
                                      url=self._url)
    #
    # ---------------------------------
    #
#
#
class ComponentAssetItemGlobal(ComponentAssetItemBasic):
    __slots__ = ['_url', '_asset_number', '_comp_push']

    def __init__(self, asset_number: int, url: str):
        """
        """
        super().__init__(asset_number, url=url)
        self._comp_push = CompPush(asset_number, url=self._url)
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return AssetComponentItem(number, url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')    
    #
    def __setitem__(self, name: int | str,
                    values: tuple | list | dict | int | str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise f"Item {name} already exist"
        except ValueError:
            self._comp_push(name, values)
    #
    # ---------------------------------
    #
#
# -----------------------------------
#
#
# -----------------------------------
#
class ComponentItemBasic(WCDB_read):
    __slots__ = ['_url', '_db_name', '_project', '_component',
                 '_component_number', '_weight', '_assembly'
                 '_coordinates', '_gcs', 'LAT', '_region']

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
                    WHERE AssetComponent.number = {self._component_number} \
                    AND AssetComponent.asset_number = Asset.number;"
        rows = self.pull(table, fetchall=False)
        return rows
    #
    #def _pull_organization(self, number:int|None=None):
    #    """
    #    """
    #    items = self._pull_data(query='Organization',
    #                            number=number,
    #                            timestamp=False)
    #    return OrganizationItem._make(items)
    #
    # -----------------------------------
    #
    def assembly(self, items: list|tuple|dict|None = None):
        """ """
        if items:
            1/0        
        return self._assembly
    #
    # -----------------------------------    
    #
    #
    #@property
    #def assembly(self):
    #    """ """
    #    return self.zone
    #
    @property
    def datum(self):
        """ Asset's datum """
        table = f"SELECT datum_number \
                  FROM AssetComponent\
                WHERE AssetComponent.number = {self._component_number};"
        row = self.pull(table, fetchall=False)
        # no trans in Component
        coord = self._coordinate(number=row[0])
        return coord
    #
    @property
    def coordinates(self):
        """
        Component coordinates
        """
        table = f"SELECT coord_number, datum_number \
                  FROM AssetComponent\
                  WHERE number = {self._component_number};"
        row = self.pull(table, fetchall=False)
        #
        # Component shouldn't have transformation?
        return self._coord_system(number=row[0],
                                  transformation=None,
                                  datum=row[1])
    #
    @property
    def asset(self):
        """ """
        data = self._pull_asset()
        return self._asset(number=data[0])
    #
    # ---------------------------------
    #
    def find_zone(self, coordinates: list):
        """ """
        for key, item in self._assembly.items():
            if item.isin_zone(coordinates):
                return key #item.name
        coord = [item.value for item in coordinates]
        raise IOError(f' Zone not found for coord: {coord}')
    #
    # -----------------------------------
    #
    #
    def plot_vista(self, zones: list | tuple | None = None,
                   items: bool = True,
                   legend: bool = True, view: bool = True):
        """ """
        return self._assembly.plot_vista(zones, items,
                                         legend, view)

    #
    #def plot(self, zones: list | tuple | None = None,
    #         items: bool = True,
    #         legend: bool = True, view: bool = True):
    #    """ """
    #    return self.zone.plot(zones, items, legend, view)
    #
    #
    # -----------------------------------    
    #
    def _get_df(self):
        """ """
        data = self._pull_item()
        newdata = []
        for item in data:
            asset = self._pull_data(query='Asset',
                                    number=item[2],
                                    timestamp=False)

            org = self._pull_data(query='Organization',
                                  number=asset[3],
                                  timestamp=False)

            staff = self._pull_data(query='OrgResource',
                                    number=item[6],
                                    timestamp=False)

            newdata.append([*item[:2], org[1], asset[1], *item[3:6],
                            staff[1], item[-2], item[-1]])
        #
        cols = ['number', 'name', 'organization', 'asset',
                'design', 'build_year', 'fabrication_yard',
                'originator', 'timestamp', 'remarks']
        return self.db.DataFrame(newdata, columns=cols)
    #
    # -----------------------------------
    #
    def report(self):
        """ """
        return ComponentCurrentItemReport(component_number=self._component_number,
                                          url=self._url)
    #
    # -----------------------------------
    #
    #
    def _tree_query(self):
        """ """
        table = {'select': deque(['Asset.number', 'Asset.name', 
                                  'AssetComponent.name',
                                  'AssetAssembly.name', 
                                  ]),
                 'case': deque([]),
                 'from': deque(['Asset']),
                 'inner': deque([('AssetComponent', 'Asset.number = AssetComponent.asset_number'),
                                 ('AssetAssembly', 'AssetAssembly.component_number = AssetComponent.number'),
                                 #('AssetComponent', 'AssetComponent.number = WeightGroupBreakdown.component_number'),
                                 #('WeightGroupPhase', 'WeightGroupPhase.group_number = WeightGroup.number'),
                                 #('ProjectPhase', 'ProjectPhase.project_number = Project.number')
                                 ]),
                 
                 #'where': deque([f'Asset.number = {self._asset_number}']),
                 'where': deque([f"AssetComponent.number = {self._component_number}"]),
                 'group_by': deque([]),
                 'order': deque([]),
                 }
        return table
    #
    @property
    def tree(self):
        """ """
        #
        table = self._tree_query()
        table2 = self.builder.table(table)
        data = self.pull(table2, fetchall=True)
        
        #data = [[*item[:-1], 0] if item[-1] is None else item
        #         for item in data ]

        #data = sorted(data, key=itemgetter(-1))        
        #
        data = list(map(list, zip(*data)))
        cols =['asset_number', 'asset', 
               'component', 'assembly', 
               #'description', 'date',
               #'group_predecessor'
               ]
        data = {item: data[x] for x, item in enumerate(cols)}
        #
        df = self.db.DataFrame(data, columns=cols)
        #
        test = Tree()
        return test.asset(df, self._url)  
    #
    # -----------------------------------
    #    
#
#
# -----------------------------------
#
class ComponentItemOrgBasic(ComponentItemBasic):
    __slots__ = ['_url', '_db_name', '_project', '_component',
                 '_component_number', '_weight', '_assembly',
                 '_coordinates', '_gcs', 'LAT', '_region']

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(component_number, url=url)
        self._assembly = AssemblyOrgBasicALM(component_number,
                                      url=url)
    #
    # ---------------------------------
    #
    def _pull_item(self, item :str ='*'):
        """ """
        # get components
        table = f"SELECT {item} FROM AssetComponent\
                        WHERE number = '{self._component_number}' ;"
        rows = self.pull(table, fetchall=True)
        return rows
    #
    # -----------------------------------    
    #
    #@property
    #def zone(self):
    #    """ """
    #    return AssemblyOrgBasic(component_number=self._number,
    #                             url=self._url)
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        table = f"SELECT AssetComponent.number,  AssetComponent.name,\
                        Organization.name, Asset.name,\
                        AssetComponent.design, AssetComponent.build_year,\
                        AssetComponent.fabrication_yard, Item.name,\
                        OrganizationStaff.name, AssetComponent.timestamp, AssetComponent.description\
                        FROM AssetComponent\
                        INNER JOIN Item on Item.component_number = AssetComponent.number\
                        INNER JOIN Asset ON Asset.number = AssetComponent.asset_number\
                        INNER JOIN AssetOrganization ON Asset.number = AssetOrganization.asset_number\
                        INNER JOIN Organization ON Organization.number = AssetOrganization.organization_number\
                        INNER JOIN OrganizationStaff ON OrganizationStaff.number = Asset.originator_number\
                        INNER JOIN ItemStatus on ItemStatus.item_number = item.number\
                        AND AssetComponent.number = {self._component_number}\
                        AND ItemStatus.installed = 1;"
        data = self.pull(table, fetchall=True)
        #
        cols = ['number', 'name', 'organization', 'asset',
                'design', 'build_year', 'fabrication_yard',
                'item', 'originator', 'timestamp', 'description']
        return self.db.DataFrame(data, columns=cols)
#
#
class AssetComponentItem(ComponentItemBasic):
    __slots__ = ['_url', '_component',
                 '_component_number', '_assembly']

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(component_number, url=url)
        self._assembly = AssemblyComponent(component_number, url=url)
    #
    # ---------------------------------
    #
    def _pull_item(self, item :str ='*'):
        """ """
        # get components
        table = f"SELECT {item} FROM AssetComponent\
                        WHERE number = '{self._component_number}' ;"
        rows = self.pull(table, fetchall=True)
        return rows
    #
    # -----------------------------------    
    #
    #
    #
    # -----------------------------------    
    #
#
# -----------------------------------
#
class CompPush(PushGeneral):
    __slots__ = ['_url', '_db_name',
                 '_asset_number']

    def __init__(self, asset_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._asset_number = asset_number
    #
    # -----------------------------------
    #
    def _push_item(self, name: str, values: dict)->int:
        """ """
        date = datetime.datetime.now().isoformat()
        #
        # get component
        newval = self.update(name, values)
        newval.update({'asset_number': self._asset_number,
                       'timestamp': date ,})
                       #'coord_number' : coord_number, 
                       #'datum_number': datum_number,})        
        for key, item in values.items():
            try:
                keyword = self._comp_keyword(key)
            except IOError:
                continue

            match keyword:
                case 'design':
                    newval['design'] = item
                case 'build_year':
                    newval['build_year'] = item
                case 'fabrication_yard':
                    newval['fabrication_yard'] = item
                case 'timestamp':
                    newval['timestamp'] = item
                case 'coordinate':
                    (coord_number,
                     trans_number,
                     datum_number) = self.push_coordinate(item)
                    newval['coord_number'] = coord_number
                    #newval['trans_number'] = trans_number
                    newval['datum_number'] = datum_number
                #case _:
                #    pass
        #
        cols = list(newval.keys())
        col_values = list(newval.values())
        number =self._push_data(table='AssetComponent',
                                cols=cols, values=col_values)
        return number
    #
    #
    def push_component(self, name :str,
                       facility :str,
                       organization :str,
                       originator: str,
                       remarks: str,
                       design :str |None = None,
                       build_year :int |None = None,
                       fabrication_yard :str |None = None,
                       documents :list |None =None,
                       date :str |None =None
                       ):
        """ """
        if not date:
            date = datetime.datetime.now().isoformat()
        # get region number:
        table = f"SELECT number from Organization WHERE name = '{organization}' ;"
        rows = self.pull(table)
        sub_number = rows[0]
        #
        # Originator
        table = f"SELECT number FROM Resource WHERE name = '{originator}';"
        originator_number = self.pull(table)[0]
        #
        #
        table = f"SELECT EXISTS(SELECT 1 FROM Facility \
                  WHERE name = '{facility}' \
                  AND organization_number = {sub_number}  LIMIT 1);"
        facility_number = self.pull(table)[0]
        #
        document_number = None
        if documents:
            # push document items
            document_number = self.push_document(reference=name, items=documents)
        #
        cols = ['name', 'facility_number', 'design',
                'build_year', 'fabrication_yard',
                'originator_number',
                'document_number' ,'timestamp', 'remarks']
        values = [name, facility_number, design,
                  build_year, fabrication_yard, originator_number,
                  document_number, date, remarks]
        self._push_data(table='Component', cols=cols, values=values)
    #
    # -----------------------------------
    #
    @staticmethod
    def _comp_keyword(word_in :str):
        """
        """
        key = {"design": r"\b(design(ed)?)\b",
               "build_year": r"\b(build|fabricated(_|-|\s*)?year)\b",
               "fabrication_yard": r"\b(fabrication|construction(_|-|\s*)?yard)\b",
               'timestamp': r'\b(timestamp|date)\b',
               "coordinate": r"\b((coord(inate(s)?)?|datum)(_|-|\s*)?(ref(erence)?|point)?)\b",
               }
        match = find_keyword(word_in, key)
        return match
#
# -----------------------------------