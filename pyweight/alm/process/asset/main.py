# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
#from collections.abc import Mapping
#from dataclasses import dataclass
#from typing import NamedTuple
import datetime
from random import shuffle
from collections import deque
#from operator import itemgetter

# package imports
# database
from pyweight.database.utils.comms import CoordSystem
from pyweight.database.utils.db_utils import PushGeneral
from pyweight.database.process.db_read import WCDB_read
# utils
from pyweight.utils.sqlwrap.main import GeneralSQL
from pyweight.utils.textio.main import find_keyword
# Process
from pyweight.alm.process.asset.component import (ComponentAssetItemBasic,
                                                  ComponentAssetItemGlobal)
                                          #ComponentGroupBasic,
                                          #ComponentGroupGlobal,
                                          #ProjectAssetItem)

from pyweight.wcm.postprocess.asset import (AssetCurrentReport,
                                            AssetCurrentItemReport)


from pyweight.utils.textio.print_tree import Tree

#
# -----------------------------------
#
class Asset(GeneralSQL):
    __slots__ = ['_url', '_asset_push']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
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
    def __getitem__(self, name: int|str) -> AssetItemBasic:
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return AssetItemComponent(number, url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        table = f"SELECT Asset.number,  Asset.name, Organization.name,\
                    Asset.timestamp,\
                    OrganizationStaff.name, Asset.description,\
                    Project.name, WeightGroup.name\
                    FROM Asset\
                    INNER JOIN AssetOrganization ON Asset.number = AssetOrganization.asset_number\
                    INNER JOIN Organization ON Organization.number = AssetOrganization.organization_number\
                    INNER JOIN OrganizationStaff ON OrganizationStaff.number = Asset.originator_number \
                    INNER JOIN WeightGroup ON WeightGroup.asset_number = Asset.number\
                    INNER JOIN Project ON Project.number = WeightGroup.project_number;"
        # GCS.latitude, GCS.longitude, 
        #  INNER JOIN GCS ON Asset.gcs_number = GCS.number\
        data = self.pull(table, fetchall=True)
        #
        cols = ['number', 'name',  'organization', #'latitude', 'longitude',
                'timestamp', 'originator', 'description',
                'project', 'group']
        return  self.db.DataFrame(data, columns=cols)
    #
    # -----------------------------------
    #
    #def report(self):
    #    """ """
    #    return AssetReport(url=self._url)
    #
    # -----------------------------------
    #
    #
    # -----------------------------------
    #
   
#
class AssetGlobal(Asset):
    __slots__ = ['_url', '_asset_push']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
        self._asset_push = AssetPush(url=self._url)
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*'):
        """ """
        table = f"SELECT {item} FROM Asset; "
        return self.pull(table, fetchall=True)
    #
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int|str) -> AssetItemBasic:
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return AssetItemComponentGlobal(number, url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    #
    def __setitem__(self, name: int|str,
                     values: tuple|list|dict|int|str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise f"Item {name} already exist"
        except ValueError:
            #name = self._labels[idx]
            self._asset_push(name, values)
    #
    # -----------------------------------
    #
    #def structure(self):
    #    """ """
    #    1 / 0
#
# -----------------------------------
#
class AssetPush(PushGeneral):
    __slots__ = ['_url', '_db_name']

    def __init__(self,  url: str):
        """
        """
        super().__init__(url=url)
    #
    def _push_item(self, name: str, values: dict)->int:
        """ """
        #
        #
        # Datum
        #newval = {'name': name,}
        #for key, item in values.items():
        #    try:
        #        keyword = self._asset_keyword(key)
        #    except IOError:
        #        continue
        #    #
        #    match keyword:
        #        case 'datum':
        #            (coord_number,
        #             trans_number,
        #             datum_number) = self.push_coordinate(values=item)
        #                                                  #coord_system='global')
        #            newval['coord_number'] = coord_number
        #            newval['trans_number'] = trans_number
        #            #newval['datum_number'] = datum.number
        #        #case 'timestamp':
        #        #    newval['timestamp'] = item
        #
        #cols = list(newval.keys())
        #col_values = list(newval.values())
        #datum_number = self._push_data(table='Datum', cols=cols,
        #                               values=col_values)
        #
        # -----------------------------------
        # Asset
        newval = self.update(name, values)
        #newval.update({'timestamp': date,})
        #for key, item in values.items():
        #    try:
        #        keyword = self._asset_keyword(key)
        #    except IOError:
        #        continue
        #    match keyword:
        #        #
        #        case 'coordinate':
        #            (coord_number,
        #             trans_number,
        #             datum_number) = self.push_coordinate(item)
        #            newval['coord_number'] = coord_number
        #        #case 'timestamp':
        #        #    newval['timestamp'] = item
        #
        cols = list(newval.keys())
        col_values = list(newval.values())
        asset_number = self._push_data(table='Asset', cols=cols,
                                       values=col_values)
        #
        # -----------------------------------
        # Category
        #date = datetime.datetime.now().isoformat()
        #newval = self.update(name, values)
        #newval.update({'asset_number': asset_number,})
        #for key, item in values.items():
        #    try:
        #        keyword = self._asset_keyword(key)
        #    except IOError:
        #        continue
        #    #
        #    match keyword:
        #        #case 'structure':
        #        #    #structure = item
        #        #    newval['category_number'] = item.number
        #        case 'category':
        #            newval['branch_number'] = item.number
        #        case 'structure':
        #            newval['structure_number'] = item.number
        #
        #cols = list(newval.keys())
        #col_values = list(newval.values())
        #self._push_data(table='AssetCategory', cols=cols,
        #                values=col_values)
        #
        # -----------------------------------
        # Industry
        newval = self.update(name, values)
        newval.update({'asset_number': asset_number,})
        #newval = {#'name': name,
        #          'timestamp': date,
        #          'asset_number': asset_number,}
        for key, item in values.items():
            try:
                keyword = self._asset_keyword(key)
            except IOError:
                continue

            match keyword:
                case 'industry':
                    industry = item
                    newval['industry_number'] = item.number
                    # Industry
                    #industry.push_item(values)
                case 'category':
                    newval['category_number'] = item.number
                case 'branch':
                    newval['branch_number'] = item.number
                #case 'structure':
                #    newval['structure_number'] = item.number
        #
        newval.pop('name')
        cols = list(newval.keys())
        col_values = list(newval.values())
        self._push_data(table='AssetIndustry', cols=cols,
                        values=col_values)
        #
        # -----------------------------------
        # Organization
        newval = self.update(name, values)
        newval.update({'asset_number': asset_number,})
        #newval = {#'name': name,
        #          'timestamp': date,
        #          'asset_number': asset_number,}
        for key, item in values.items():
            try:
                keyword = self._asset_keyword(key)
            except IOError:
                continue

            match keyword:
                #case 'industry':
                #    industry = item
                #    newval['industry_number'] = item.number
                #    # Industry
                #    industry.push_item(values)
                case 'organization':
                    newval['organization_number'] = item.number
        #
        newval.pop('name')
        cols = list(newval.keys())
        col_values = list(newval.values())
        self._push_data(table='AssetOrganization', cols=cols,
                        values=col_values)        
        #
        return asset_number
    #
    #
    def _push_offshore(self, category_number:int,
                      originator_number:int,
                       asset_type: str,
                       LAT:float,
                       description: str,
                       coordinates:list,
                       date:str|None=None
                       ):
        """ """
        if not date:
            date = datetime.datetime.now().isoformat()
        # Industry
        #cols = ['asset_number', 'type',
        #        'originator_number', 'timestamp']
        #values = [facility_number, 'offshore',
        #          originator_number,  date]
        #
        #number = self._push_data(table='Industry', cols=cols,
        #                         values=values)
        #
        coord_number = self.push_coordinate(coordinates)
        #
        cols = ['category_number', 'type',
                'LAT', 'coord_number', 'description']
        values = [category_number, asset_type,
                  LAT,  coord_number, description]
        self._push_data(table='CategoryOffshore', cols=cols, values=values)
        #1 / 0
    #    
    # ---------------------------------
    #
    @staticmethod
    def _asset_keyword(word_in:str):
        """
        """
        key = {"organization": r"\b(org(anization)?|company)\b",
               "industry": r"\b(industry)\b",
               "category": r"\b(category)\b",
               "branch": r"\b(branch)\b",
               #"structure": r"\b(structure)\b",
               #"coordinate": r"\b(coord(inate(s)?)?|datum(_|-|\s*)?(reference|point)?)\b",
               'timestamp': r'\b(timestamp|date)\b',}
        match = find_keyword(word_in, key)
        return match
    #
    #@staticmethod
    #def _gcs_keyword(word_in:str):
    #    """
    #    """
    #    key = {"latitude": r"\b(latitude)\b",
    #           'longitude': r'\b(longitude)\b',}
    #    match = find_keyword(word_in, key)
    #    return match
    #
    #
#
# -----------------------------------
#
class AssetItemBasic(WCDB_read):
    __slots__ = ['_url', '_db_name', '_region',
                 '_asset_number', '_zone', '_weight',
                 '_industry']

    def __init__(self, number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._asset_number = number
    #
    # -----------------------------------
    #
    def component(self, items: list|tuple|dict|None = None):
        """ """
        if items:
            1 / 0        
        return self._component
    #    
    # -----------------------------------
    #
    def _pull_asset(self, item: str = '*',
                  fetchall: bool = False):
        """ """
        table = f"SELECT Asset.{item} \
                  FROM Asset\
                    WHERE Asset.number = {self._asset_number};"
        row = self.pull(table, fetchall=fetchall)
        #row = self._get_asset(item)
        #self._gcs = self._pull_GCS(number=row[2])
        #self._coordinates=  self._pull_coord(row[3])
        # TODO : is this need it?
        #self._industry = self._pull_industry()
        return row
    #
    def _pull_structure(self, item: str = '*',
                        fetchall: bool = False):
        """ """
        table = f"SELECT {item} FROM AssetStructure\
                    WHERE AssetStructure.asset_number = {self._asset_number};"
        row = self.pull(table, fetchall=fetchall)
        return row
    #
    def _pull_item(self):
        """
        ['number', 'name', 'organization', 'latitude', 'longitude',
        'timestamp', 'originator', 'description']
        """
        table = f"SELECT Asset.number,  Asset.name, Organization.name,\
                    Asset.timestamp,\
                    OrganizationStaff.name, Asset.description\
                    FROM Asset\
                    INNER JOIN AssetOrganization ON Asset.number = AssetOrganization.asset_number\
                    INNER JOIN Organization ON Organization.number = AssetOrganization.organization_number\
                    INNER JOIN OrganizationStaff ON OrganizationStaff.number = Asset.originator_number\
                    AND Asset.number = {self._asset_number} ;"
        # GCS.latitude, GCS.longitude,
        # INNER JOIN GCS ON Asset.gcs_number = GCS.number\
        rows = self.pull(table, fetchall=True)
        return rows
    #
    # -----------------------------------
    #
    @property
    def number(self):
        """ """
        return self._asset_number
    #
    @property
    def name(self):
        """ """
        name = self._pull_asset('name')
        return name[0]
    #
    @property
    def coordinates(self):
        """"""
        row = self._pull_structure('coord_number')
        
        coord = self._coordinate(number=row[0])
        return CoordSystem(number=row[0],
                           datum=row[0],
                           Local=coord,
                           Global=coord)
    #
    # -----------------------------------
    #def report(self):
    #    """ """
    #    return AssetItemReport(number=self.number, url=self._url)
    #    
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        data = self._pull_item()
        cols = ['number', 'name', 'organization',
                'timestamp', 'originator', 'description']
        return self.db.DataFrame(data, columns=cols)
    #
    # -----------------------------------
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
                 
                 'where': deque([f'Asset.number = {self._asset_number}']),
                 #'and_where': deque([f"Project.number = {self._project_number}"]),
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
        #1 / 0
    #    
    # -----------------------------------
    #
#
# -----------------------------------
#
class AssetItemComponent(AssetItemBasic):
    __slots__ = ['_url', '_db_name', '_component',
                 '_asset_number', '_zone', '_weight', '_industry',
                 '_coordinates', '_gcs', 'LAT', '_region']

    def __init__(self, asset_number: int, url: str):
        """
        """
        super().__init__(asset_number, url=url)
        self._component = ComponentAssetItemBasic(asset_number=asset_number,
                                                  url=url)
    #
    # -----------------------------------
    #
    def _get_asset(self, item: str = '*'):
        """ """
        table = f"SELECT {item} FROM Asset\
                    WHERE number = '{self._asset_number}';"
        row = self.pull(table)
        return row
    #
    # -----------------------------------
    #
    def report(self):
        """ """
        return AssetCurrentItemReport(number=self._asset_number,
                                      url=self._url)
    #
    # -----------------------------------
    #
    # -----------------------------------     
    #
    def plot_vista(self, components: list | tuple | None = None,
                   items: bool = True,
                   legend: bool = True,
                   view: bool = True):
        """ """
        import pyvista as pv
        from cycler import cycler
        #
        if not components:
            components = self._component
        else:
            components = {item: self._component[item]
                          for item in components}
            #components = [self._component[x] for x in idx]
        #
        #pv.global_theme.color_cycler = 'default'
        #pl = pv.Plotter()
        #pl.renderer.set_color_cycler(color_list)
        mesh_total = {}
        for name, component in components.items():
            # get assembly
            mesh_total[name] = component.plot_vista(view=False)
        #
        #
        color_list =  ['#1f77b4', '#ff7f0e',
                       '#2ca02c', '#d62728',
                       '#9467bd', '#8c564b',
                       '#e377c2', '#7f7f7f',
                       '#bcbd22', '#17becf',
                       '#9932cc', '#8a2be2',
                       '#ff00ff', '#ff69b4']
        shuffle(color_list)
        #
        colors = cycler('color', color_list)()
        #pv.global_theme.color_cycler = 'default'
        pl = pv.Plotter()
        for key, mesh in mesh_total.items():
            color_step = next(colors)['color']
            for name, item in mesh['zone'].items():
                pl.add_mesh(item,
                            color=color_step,
                            label=name,
                            opacity=0.25)
            #
            for name, item in mesh['equipment'].items():
                pl.add_mesh(item,
                            color='lime',
                            # label=key,
                            opacity=1.0)
            #
            for name, item in mesh['item'].items():
                pl.add_mesh(item,
                            color='red',
                            # label=key,
                            opacity=1.0)
        #
        if legend:
            pl.add_legend()
        #
        pl.show_axes()
        pl.show()
#
# -----------------------------------
#
class AssetSpecsPush(PushGeneral):
    __slots__ = ['_url', '_db_name']

    def __init__(self,  asset_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._asset_number = asset_number
    #
    def _push_item(self, name: str, values: dict)->int:
        """ """
        operation = None
        category = None
        #
        newval = self.update(name, values)
        newval.update({'asset_number': self._asset_number})
        for key, item in values.items():
            try:
                keyword = self._specs_keyword(key)
            except IOError:
                continue
            #
            match keyword:
                case 'structure':
                    newval['structure_number'] = item.number
                    operation = item.operation
                    category = item.category
                case 'coordinate':
                    (coord_number,
                     trans_number,
                     datum_number) = self.push_coordinate(item)
                    newval['coord_number'] = coord_number
                #case 'water_depth':
                #    newval['water_depth'] = item.value
                #case 'gcs':
                #    gcs_number = self._push_GCS(item)
                #    newval['gcs_number'] = gcs_number
                case 'timestamp':
                    newval['timestamp'] = item
        #
        # -----------------------------------
        # Structure
        #newval = self.update(name, values)
        #newval.update({'asset_number': self._asset_number,})
        #for key, item in values.items():
        #    try:
        #        keyword = self._asset_keyword(key)
        #    except IOError:
        #        continue
        #    match keyword:
        #        case 'structure':
        #            newval['structure_number'] = item.number
        #
        #
        newval.pop('name')
        cols = list(newval.keys())
        col_values = list(newval.values())
        number = self._push_data(table='AssetStructure', cols=cols,
                                 values=col_values)
        #
        # -----------------------------------
        # Structure Operation
        if not operation:
            raise IOError('Structure Operation missing')
        #
        newval = self.update(name, values)
        #newval.update({'asset_number': self._asset_number})
        newval.pop('name')
        match operation:
            case 'offshore':
                for key, item in values.items():
                    try:
                        keyword = self._specs_offshore(key)
                    except IOError:
                        continue
                    #
                    match keyword:
                        case 'structure':
                            newval['structure_number'] = item.number
                        case 'water_depth':
                            newval['water_depth'] = item.value
                        case 'gcs':
                            gcs_number = self._push_GCS(item)
                            newval['gcs_number'] = gcs_number
                #
                cols = list(newval.keys())
                col_values = list(newval.values())
                number_ops = self._push_data(table='StructureOffshore', cols=cols,
                                             values=col_values)
            case 'onshore':
                for key, item in values.items():
                    try:
                        keyword = self._specs_onshore(key)
                    except IOError:
                        continue
                    #
                    match keyword:
                        case 'structure':
                            newval['structure_number'] = item.number
                        case 'gcs':
                            gcs_number = self._push_GCS(item)
                            newval['gcs_number'] = gcs_number
                #
                cols = list(newval.keys())
                col_values = list(newval.values())
                number_ops = self._push_data(table='StructureOnshore', cols=cols,
                                             values=col_values)
            case 'marine':
                raise NotImplementedError
            case 'aerospace':
                raise NotImplementedError
        #
        #match category:
        #    case 'fixed'|'tlp'|'spar'|'semi'|'jackup','fpso'|'pso':
        #        for key, item in values.items():
        #            try:
        #                keyword = self._specs_fixed(key)
        #            except IOError:
        #                continue
        #            #
        #            match keyword:
        #                case 'gcs':
        #                    gcs_number = self._push_GCS(item)
        #                    newval['gcs_number'] = gcs_number
        #
        return number
    #
    def _push_GCS(self, values:list|tuple|dict)->int:
        """
        """
        newvals = {'latitude': None, 'longitude': None,}
        if isinstance(values, list|tuple):
            newvals['latitude'] = values[0].value
            newvals['longitude'] = values[1].value
        elif isinstance(values, dict):
            for key, item in values.items():
                keyword = self._gcs_keyword(key)
                match keyword:
                    case 'latitude':
                        newvals['latitude'] = item.value
                    case 'longitude':
                        newvals['longitude'] = item.value
        else:
            raise IOError(' input data not valid')
        #
        cols = list(newvals.keys())
        newvals = list(newvals.values())
        lastrowid = self._push_data(table='GCS', cols=cols, values=newvals)
        return lastrowid    
    #
    # -----------------------------------
    #
    @staticmethod
    def _specs_keyword(word_in:str):
        """ """
        key = {"structure": r"\b(structure)\b",
               #"water_depth": r"\b(water(_|-|\s*)?depth)\b",
               "coordinate": r"\b(coord(inate(s)?)?|datum(_|-|\s*)?(reference|point)?)\b",
               #'gcs': r'\b(g(lobal)?(_|-|\s*)?c(oord(inate)?)?(_|-|\s*)?s(ystem)?)\b',
               }
        match = find_keyword(word_in, key)
        return match
    #
    @staticmethod
    def _gcs_keyword(word_in:str):
        """
        """
        key = {"latitude": r"\b(latitude)\b",
               'longitude': r'\b(longitude)\b',}
        match = find_keyword(word_in, key)
        return match
    #
    @staticmethod
    def _specs_offshore(word_in:str):
        """ """
        key = {"structure": r"\b(structure)\b",
               "water_depth": r"\b(water(_|-|\s*)?depth)\b",
               'gcs': r'\b(g(lobal)?(_|-|\s*)?c(oord(inate)?)?(_|-|\s*)?s(ystem)?)\b',
               }
        match = find_keyword(word_in, key)
        return match
    #
    @staticmethod
    def _specs_onshore(word_in:str):
        """ """
        key = {"structure": r"\b(structure)\b",
                'gcs': r'\b(g(lobal)?(_|-|\s*)?c(oord(inate)?)?(_|-|\s*)?s(ystem)?)\b',
               }
        match = find_keyword(word_in, key)
        return match
#
#
class AssetItemComponentGlobal(AssetItemBasic):
    __slots__ = ['_url', '_asset_number', '_component',
                 '_category', '_industry']

    def __init__(self, asset_number: int, url: str):
        """
        """
        super().__init__(asset_number, url=url)
        self._component = ComponentAssetItemGlobal(asset_number,
                                                   url=url)
        #self._category = CategoryAssetGlobal(asset_number,
        #                                    url=url)
        #self.industry = IndustryAsset(asset_number, url=url)
        #
        self._push_specs = AssetSpecsPush(asset_number, url=url)
    #
    #
    # -----------------------------------
    #
    def _get_asset(self, item: str = '*'):
        """ """
        table = f"SELECT {item} FROM Asset\
                    WHERE number = '{self._asset_number}' ;"
        row = self.pull(table)
        return row
    #
    # -----------------------------------
    #
    @property
    def specifications(self):
        """ """
        table = f"SELECT Category.name, Branch.name, Structure.name\
                  FROM AssetCategory \
                  INNER JOIN CategoryStructure ON AssetCategory.structure_number = CategoryStructure.structure_number\
                  INNER JOIN Category ON CategoryStructure.category_number = Category.number\
                  INNER JOIN Structure ON AssetCategory.structure_number = Structure.number\
                  INNER JOIN Branch ON AssetCategory.Branch_number = Branch.number\
                  WHERE AssetCategory.asset_number = '{self._asset_number}' \
                  ;"
        row = self.pull(table)
        1 / 0
        #return self.structure[row[0]].structure[row[1]]
    #
    @specifications.setter
    def specifications(self, values: dict):
        """ """
        number = self._push_specs(self.name, values)
        #return number
    #
    # -----------------------------------
    #
#
#
class AssetOrgBasic(GeneralSQL):
    __slots__ = ['_url', '_org_number', '_asset_push']
                # '_description', '_number']

    def __init__(self, organization_number:int, url: str):
        """
        """
        super().__init__(url=url)
        self._org_number = organization_number
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*'):
        """ """
        table = f"SELECT Asset.{item} \
                  FROM Asset \
                  INNER JOIN AssetOrganization ON Asset.number = AssetOrganization.asset_number\
                  INNER JOIN Organization ON Organization.number = AssetOrganization.organization_number\
                  AND Organization.number = '{self._org_number}'; "
        return self.pull(table, fetchall=True)
    #
    #
    # -----------------------------------
    #
    def __getitem__(self, name: int|str) -> AssetItemComponent:
        """
        name : Component id
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return AssetItemComponent(number, url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    #
    #
    # -----------------------------------
    #
    def report(self):
        """ """
        return AssetCurrentReport(url=self._url)
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        # TODO: this is duplicated
        table = f"SELECT Asset.number,  Asset.name, Organization.name,\
                    Asset.timestamp,\
                    OrganizationStaff.name, Asset.description\
                    FROM Asset\
                    INNER JOIN AssetOrganization ON Asset.number = AssetOrganization.asset_number\
                    INNER JOIN Organization ON Organization.number = AssetOrganization.organization_number\
                    INNER JOIN OrganizationStaff ON OrganizationStaff.number = Asset.originator_number\
                    AND Organization.number = {self._org_number} ;"
        # GCS.latitude, GCS.longitude, 
        # INNER JOIN GCS ON Asset.gcs_number = GCS.number\
        data = self.pull(table, fetchall=True)
        #
        cols = ['number', 'name',  'organization', #'latitude', 'longitude',
                'timestamp', 'originator', 'description']
        return  self.db.DataFrame(data, columns=cols)
    #
    # -----------------------------------
    #
#
class AssetOrgGlobal(AssetOrgBasic):
    __slots__ = ['_url', '_org_number', '_asset_push']
                # '_description', '_number']

    def __init__(self, organization_number:int, url: str):
        """
        """
        super().__init__(organization_number, url=url)
    #
    #
    # -----------------------------------
    #
    def __getitem__(self, name: int|str) -> AssetItemComponent:
        """
        name : Component id
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return AssetItemComponent(number, url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    #
    #
    # -----------------------------------
    #
#
# -----------------------------------
#