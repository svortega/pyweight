# Copyright (c) 2020 pyweight
#
# Python stdlib imports
from collections.abc import Mapping
#from dataclasses import dataclass
from typing import NamedTuple
from math import isclose, dist
from operator import sub

from pyweight.wcm.process.item.geometry import ShapeItem
#from sqlalchemy.ext.asyncio.base import GeneratorStartableContext

# package imports
from pyweight.utils.math.vector import Vector
from pyweight.utils.textio.main import find_keyword

#
class General(Mapping):
    __slots__ = ['_labels', '_items']
    
    def __init__(self):
        """
        """
        self._labels = []
        self._items = []
    
    #
    # ---------------------------------
    #
    def __setitem__(self, name: int|str,
                    values: tuple|list|dict|int|str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise f"Item {name} already exist"
        except ValueError:
            self._labels.append(name)
            self._items.append(values)
    #
    def __getitem__(self, name: int|str) -> tuple:
        """
        """
        try:
            idx = self._labels.index(name)
            return self._items[idx]
        except ValueError:
            raise IndexError(f' Item: {name} not valid')    
    #
    def __len__(self) -> int:
        return len(self._labels)

    def __iter__(self):
        """
        """
        return iter(self._labels)

    def __contains__(self, value) -> bool:
        return value in self._labels    
#
#
# ----------------------------------
# Auxiliary Items
#
class Coordinates(NamedTuple):
    """ Cartesian coordinate system"""
    number: int
    system:str #= 'cartesian'
    x: float
    y: float
    z: float
    #
    r: float | None = None
    tetha: float | None = None
    phi: float | None = None
    #
    timestamp: str| None = None
    #user: str | None = None
    #description: str | None = None
    #transformation:Transformation | None = None
    #coordinate_system:str = 'cartesian'
    #
    # ----------------------------------
    #
    def __str__(self) -> str:
        #step = " "
        return "{:<16d} {:13s} {: 12.5f} {: 12.5f} {: 12.5f} {:13s}\n" \
               .format(self.number, str(self.coordinate_system),
                       self.x, self.y, self.z, "") # self.system

    def __eq__(self, other) -> bool:
        """
        """
        if (isclose(self.x, other.x, abs_tol=1e-03)
                and isclose(self.y, other.y, abs_tol=1e-03)
                and isclose(self.z, other.z, abs_tol=1e-03)):
            return True
        return False

    #
    # ----------------------------------
    #
    def distance(self, other):
        """ distance between two nodes"""
        #print("here")
        node1 = [self.x, self.y, self.z]
        return dist(node1[:3], other[:3])
    #
    def vector(self, other):
        """ """
        coord = [self.x, self.y, self.z]
        uv = list(map(sub, coord[:3], other[:3]))
        return Vector(a=uv)
    #
    # ----------------------------------
    #
    #def rotation(self):
    #    """ """
    #    1 / 0
    #
#
class CoordSystem(NamedTuple):
    """ """
    number: int
    datum: int
    Local: Coordinates
    Global: Coordinates
    #
    # ----------------------------------
    #
    @property
    def local(self):
        """ """
        return self.Local
    #
    #@property
    #def global(self):
    #    """ """
    #    return self.Global    
    #
    # ----------------------------------
    #
    def __str__(self) -> list:
        """ """
        printout = ""
        printout += "{:}\n".format(87 * "_")
        printout += f"Coordinate: {self.number}, Datum: {self.datum}\n"
        printout += "{:13s} {: 12.5f} {: 12.5f} {: 12.5f}\n"\
                        .format('Local', self.Local.x, self.Local.y, self.Local.z)
        printout += "{:13s} {: 12.5f} {: 12.5f} {: 12.5f}\n"\
                        .format('Global', self.Global.x, self.Global.y, self.Global.z)       
        #
        #return "{:<16d} {:13s} {: 12.5f} {: 12.5f} {: 12.5f} {:13s}\n" \
        #       .format(self.number, str(self.coordinate_system),
        #               self.x, self.y, self.z, "") # self.system
        return printout
#
class DatumItem(NamedTuple):
    """ Cartesian coordinate system"""
    number: int
    name: str
    coordinates: Coordinates
    timestamp: str| None = None
    description: str | None = None    
#
class EquipmentItem(NamedTuple):
    """ Cartesian coordinate system"""
    number: int
    name: str
    shape: ShapeItem
    position: Coordinates
#
#
class Mass(NamedTuple):
    """ Mass """
    number: int
    mass_type:str
    unit:float
    quantity:float
    net:float
    net_allowance:float
    CoG:tuple
    timestamp: str| None = None
    description: str | None = None
    #
    # ----------------------------------
    #
    #def CoG(self, system:str = 'global'):
    #    """
    #    """
    #    return [self.x, self.y, self.z, self.system]
    #
    #
    # ----------------------------------
    #
    def __str__(self) -> str:
        """ """
        output = "\n"
        output +=  "{:<16d} {:13s} {: 12.5f} {: 12.5f} {: 12.5f} {: 12.5f}, {: 12.5f}\n" \
               .format(self.number, str(self.mass_type),
                       self.unit, self.quantity, self.net,
                       self.net_allowance, self.gross)
        output += "\n"
        output += self.CoG.__str__()
        output += "\n"
        return output
    # ----------------------------------
    #
    #
    @property
    def gross(self):
        """Gross weight"""
        return self.net * (1 + self.net_allowance)
#
class GCS(NamedTuple):
    """ Cartesian coordinate system"""
    number: int
    latitude: float
    longitude: float
    timestamp: str| None = None
    description: str | None = None
    #
    # ----------------------------------
    #
    def __str__(self) -> str:
        #step = " "
        return "{:<16d} {:13s} {: 12.5f} {: 12.5f}\n" \
               .format(self.number, str(self.description),
                       self.latitude, self.longitude)
#
class Location(NamedTuple):
    """ Cartesian coordinate system"""
    number: int
    x: float
    y: float
    z: float
    system:str
    reference:str
    timestamp: str| None = None
    #user: str | None = None
    description: str | None = None
    #
    # ----------------------------------
    #
    def __str__(self) -> str:
        #step = " "
        return "{:<16d} {:13s} {:13s} {: 12.5f} {: 12.5f} {: 12.5f}\n" \
               .format(self.number, self.system, str(self.description),
                       self.x, self.y, self.z)
#
#
class ItemUnit(NamedTuple):
    """ """
    number: int
    name:str
    tag: str | None
    serial_number: str | None
    status: str
    mass: tuple
    equipment:tuple | None
    #coordinate: Coordinates
    #dimension: ShapeDimension
    #foorprint: FootPrint
    document: tuple | None = None
    
#
#
class AssetOrg(NamedTuple):
    """ """
    number: int
    name:str
    organization:tuple
    coordinates: Coordinates
    originator: tuple | None = None
    document: tuple | None = None
    timestamp: str| None = None
    description: str | None = None
#
class AssetComponent(NamedTuple):
    """ Project"""
    number: int
    name:str
    asset: AssetOrg
    coordinates: Coordinates
    design:dict
    build_year:str | None = None
    fabrication_yard: str | None = None
    originator: tuple | None = None
    document: tuple | None = None
    timestamp: str| None = None
    description: str| None = None
    #
    def __str__(self) -> str:
        """ """
        #col_lenght = [len(str(self.number)), len(self.name),
        #                  len(self.email), len(self.organization)]
        output = "\n"
        output += "{:}\n".format(80 * "_")
        output += "|  number  |   name   |       asset        |  organization  | \n"
        output += f"| {self.number:8d} | {self.name:8s} | {self.asset:18s} | {self.organization:14s} |"
        output += "\n"
        return output
#
class AssetAssembly(NamedTuple):
    """ Project"""
    number: int
    name:str
    asset: str
    component: str
    item: tuple
    originator: tuple | None = None
    document: tuple | None = None
    timestamp: str| None = None
#
#
class PersonnelItem(NamedTuple):
    """ """
    number: int
    name:str
    first_name:str
    middle_name:str | None
    last_name:str
    country:str | None = None
    email: str | None = None
    telephone:str | None = None
    timestamp: str| None = None
#
#
class OrganizationItem(NamedTuple):
    """ """
    number: int
    name:str
    contry: str
    adress: str | None
    contact: str | None
    email: str | None
    telephone: str | None
    originator: str | None
    documentation: list | None = None
    timestamp: str| None = None
    description: str | None = None
#
class ResourceOrg(NamedTuple):
    """ """
    number: int
    name:str
    personnel: PersonnelItem
    organization: OrganizationItem
    email: str
    timestamp: str| None = None
    #
    def __str__(self) -> str:
        """ """
        col_lenght = [len(str(self.number)), len(self.name),
                          len(self.email), len(self.organization)]
        output = "\n"
        output += "{:}\n".format(80 * "_")
        output += "|  number  |   name   |       email        |  organization  | \n"
        output += f"| {self.number:8d} | {self.name:8s} | {self.email:18s} | {self.organization:14s} |"
        output += "\n"
        return output
#
class WeightDiscipline(NamedTuple):
    """ """
    number: int
    name:str
    branch: str
    code: str
    description: str | None = None
    documentation: list | None = None
#
class StatusWeight(NamedTuple):
    """ """
    number: int
    name: str
    branch: str
    code: str
    factor: float
    description: str | None = None
    documentation: list | None = None
#
class WeightTypeCase(NamedTuple):
    """ """
    number: int
    name: str
    branch: str 
    description: str | None = None
    documentation: list | None = None
    
#
class WeightGroupOut(NamedTuple):
    """ """
    number: int
    name: str
    project: str
    phase: str
    asset: str
    component: str
    ranking: int
    dependency: str
    budget_weight: str
    system: str
    description: str
    originator: tuple | None = None
#
#
class ProjectPhaseOut(NamedTuple):
    """ Project"""
    number: int
    name:str
    project:str
    ranking:int
    factor:float
    installed_flag: str|None
    description: str | None = None
#
#
class ProjectGlobalOut(NamedTuple):
    """ Project"""
    number: int
    name:str
    phase:ProjectPhaseOut
    owner:str | None = None
    timestamp: str| None = None
    description: str | None = None
#
#
class CategoryOffshore(NamedTuple):
    """ """
    number: int
    name:str
    asset:str
    asset_type:str
    gcs:GCS
    water_depth:float
    #coord_system:str
    #coordinates:Coordinates
#
#
# -----------------------------------
#
def mass_process(values:dict) :
    """ """
    mass_type: str = 'dry'
    newvals: dict = {'cog_number': None, 'net_allowance': 0.0,
                     'quantity': 1.0, 'unit': None, 'net': None}
    #
    for key, item in values.items():
        keyword = get_mass_keyword(key)
        match keyword:
            case 'type':
                mass_type = item.name
            case 'quantity':
                newvals['quantity'] = item
            case 'unit':
                newvals['unit'] = item.value
            case 'net':
                newvals['net'] = item.value
            case 'net_allowance':
                newvals['net_allowance'] = item
            case 'cog':
                newvals['cog_number'] = item
    #
    if newvals['unit'] == None and newvals['net'] != None:
        newvals['unit'] = newvals['net'] / newvals['quantity']
    elif newvals['net'] == None and newvals['unit'] != None:
        newvals['net'] = newvals['unit'] * newvals['quantity']
    elif newvals['net'] == None and newvals['unit'] == None:
        raise IOError(' Mass data missing')
    #
    return newvals, mass_type
#
def coord_process(values:dict|list|tuple|str,
                  coord_system:str) :
    """
    list:[system, x, y, z, transformation]
    """
    transform = None
    datum = None
    newvals = {'x': 0.0, 'y': 0.0, 'z': 0.0,
              'system':coord_system, }
    #
    if values:
        if isinstance(values, str):
            #newvals['system'] = get_system_keyword(values)
            datum = get_system_keyword(values)
        elif isinstance(values, list | tuple):
            # check if system
            for idx, item in enumerate(values):
                if isinstance(item, str):
                    try:
                        #newvals['system'] = get_system_keyword(item)
                        datum = item.coordinates.number
                        values.pop(idx)
                        break
                    except IOError:
                        raise IOError(f'data {item} not valid')
           #
            if isinstance(values[0], list|tuple):
                try:
                    transform = rotation_process(values=values[1])
                except IndexError:
                    pass
                values = values[0]
           # get coordinates
            coord = ['x', 'y', 'z']
            for idx, item in enumerate(coord):
                try:
                    newvals[item] = values[idx].value
                    #idx += 1
                except AttributeError:
                    raise IOError('units missing')
                except KeyError:
                    break
            # check if rotation
            try:
                transform = rotation_process(values=values[idx+1])
            except IndexError:
                pass
        elif isinstance(values, dict):
            for key, item in values.items():
                keyword = get_coord_keyword(key)
                match keyword:
                    case 'datum':
                        datum = item.coordinates.number
                        #newvals['system'] = get_system_keyword(item)
                    case 'x':
                        newvals['x'] = item.value
                    case 'y':
                        newvals['y'] = item.value
                    case 'z':
                        newvals['z'] = item.value
                    #
                    case 'rotation':
                        transform = rotation_process(values=item)
            # second pass
            for key, item in values.items():
                keyword = get_coord_keyword(key)
                match keyword:
                    case "coordinate":
                        if isinstance(item, list | tuple):
                            for idx, coord in enumerate(['x', 'y', 'z']):
                                newvals[coord] = item[idx].value
                        else:
                            raise NotImplementedError('coordinate')
                    case 'translate':
                        raise NotImplementedError('translate')
                    case 'scale':
                        raise NotImplementedError('scale')
                    case 'transformation':
                        raise NotImplementedError('transformation')
        else:
            raise IOError(' input data not valid')
    #
    return newvals, transform,  datum
#
def rotation_process(values:dict|list) -> dict :
    """ """
    newvals = {'sx': 0, 'sy': 0, 'sz': 0,
               'rx': 0, 'ry': 0, 'rz': 0,
               'tx': 0, 'ty': 0, 'tz': 0}
    #
    if isinstance(values, list|tuple):
        axis = ['rx', 'ry', 'rz']
        idx = 0
        for item in values:
            #if isinstance(item, str):
            #    newvals['system'] = get_system_keyword(item)
            #    continue
            #
            newvals[axis[idx]] = item.value
            idx += 1
    elif isinstance(values, dict):
        for key, item in values.items():
            keyword = get_transform_keyword(item)
            match keyword:
                #case 'system':
                #    newvals['system'] = get_system_keyword(item)
                case 'rx':
                    newvals['rx'] = item.value
                case 'ry':
                    newvals['ry'] = item.value
                case 'rz':
                    newvals['rz'] = item.value
    else:
        IOError('orientation input not valid')
    #
    return newvals
#
def coord_system_process(values:dict|list) -> dict :
    """ """
    if isinstance(values, list | tuple):
        1/0
    elif isinstance(values, dict):
        for key, item in values.items():
            keyword = get_system_keyword(item)
            match keyword:
                case 'system':
                    newvals['system'] = get_system_keyword(item)
#
#
def get_coord_keyword(word_in:str):
    """
    """
    key = {"x": r"\b(x|north(ing)?)\b",
           "y": r"\b(y|east(ing)?)\b",
           "z": r"\b(z|vertical|up)\b",
           "datum": r"\b((system|datum)(_|-|\s*)?(reference|point)?)\b",
           "rotation": r"\b(rotation|orientation)\b",
           "translate": r"\b(translate)\b",
           "scale": r"\b(scale)\b",
           "transformation": r"\b(transformation)\b",
           "coordinate": r"\b(coord(inate(s)?)?)\b",
           #|c(ent(re|er))?(_|-|\s*)?o(f)?(_|-|\s*)?g(ravity)?
           }
    match = find_keyword(word_in, key)
    return match
#
def get_transform_keyword(word_in:str):
    """
    Transformation T = T.R.S
    """
    key = {"sx": r"\b(scale(_|-|\s*)?x|north(ing)?)\b",
           "sy": r"\b(scale(_|-|\s*)?y|east(ing)?)\b",
           "sz": r"\b(scale(_|-|\s*)?z|vertical|up)\b",
           "rx": r"\b(rotate(_|-|\s*)?x|north(ing)?)\b",
           "ry": r"\b(rotate(_|-|\s*)?y|east(ing)?)\b",
           "rz": r"\b(rotate(_|-|\s*)?z|vertical|up)\b",
           "tx": r"\b(translate(_|-|\s*)?x|north(ing)?)\b",
           "ty": r"\b(translate(_|-|\s*)?y|east(ing)?)\b",
           "tz": r"\b(translate(_|-|\s*)?z|vertical|up)\b",
           "system": r"\b(system)\b",
           }
    match = find_keyword(word_in, key)
    return match
#
# -----------------------------------
# TODO : some duplicated
def get_system_keyword(word_in:str)  -> str:
    """
    """
    key = {#"global": r"\b(global|datum)\b",
           #"local": r"\b(local|equipment)\b",}
           "equipment": r"\b(local|equipment)\b",}
    match = find_keyword(word_in, key)
    return match
#
def get_mass_keyword(word_in:str) -> str:
    """
    """
    key = {"cog": r"\b(cog)\b",
           "quantity": r"\b(quantity)\b",
           "unit": r"\b(unit(_|-|\s*)?(mass|weight)?)\b",
           "net": r"\b(net(_|-|\s*)?(mass|weight)?)\b",
           "net_allowance": r"\b(net(_|-|\s*)?(mass|weight)?(_|-|\s*)?allowance)\b",
           "type": r"\b((mass|weight)?(_|-|\s*)?type)\b",}
    match = find_keyword(word_in, key)
    return match
#
#



    
