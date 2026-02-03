# Copyright (c) 2020 pyweight
#
#
# Python stdlib imports
from __future__ import annotations
#from dataclasses import dataclass
#from typing import NamedTuple
import datetime

# package imports
from pyweight.database.process.db_read import WCDB_readmap
from pyweight.database.process.db_new import DB_push
from pyweight.database.utils.comms import coord_process, mass_process
from pyweight.utils.sqlwrap.main import SQL_basic
from pyweight.utils.textio.main import find_keyword


class MapGeneralSQL(WCDB_readmap, DB_push):
    __slots__ = ['_url', '_db_name']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
    #
    #
    # -----------------------------------
    #
    def _groups(self, project: int|None = None)-> dict:
        """ """
        table = f"SELECT * FROM WeightGroup; "
        if project:
            1 / 0
        groups = self.pull(table, fetchall=True)
        groups = {item[0]: item[1] for item in groups}
        return groups
    #
    # -----------------------------------
    #
#
#
class PushGeneralBasic(SQL_basic):
    __slots__ = ['_url', '_db_name']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
    #
    # -----------------------------------
    #
    def update(self, name: str, values: dict):
        """ """
        date = datetime.datetime.now().isoformat()
        originator_number=None
        newval = {'name': name, 'timestamp': date,
                  'originator_number': originator_number}
        for key, item in values.items():
            try:
                keyword = get_item_keyword(key)
            except OSError:
                continue
            #
            match keyword:
                case 'description':
                    newval['description'] = item
                # case'remark':
                #    newval['remark'] = item
                case 'originator':
                    # Originator
                    # try:
                    # originator = item.name
                    originator_number = item.number
                    # except AttributeError:
                    #    originator = item
                    #    originator_number = self.pull_originator(name=originator)
                    newval['originator_number'] = originator_number
                case 'timestamp':
                    newval['timestamp'] = item                
        #
        for key, item in values.items():
            try:
                keyword = get_item_keyword(key)
            except OSError:
                continue
            #
            match keyword:
                case 'documents':
                    # push document items
                    number = self.push_document(name=name,
                                                originator_number=originator_number,
                                                items=item)
                    newval['document_number'] = number
        #
        return newval
    #
    # -----------------------------------
    #
    def pull_originator(self, name: str, org_number:int)->int:
        """ """
        table = f"SELECT number FROM OrgResource \
                  WHERE name = '{name}' \
                  AND organization_number = {org_number};"
        number = self.pull(table)[0]
        return number
    #
    # -----------------------------------
    #
    def push_document_item(self,
                           document_number: int,
                           originator_number: int,
                           title: str,
                           revision: str | None = None,
                           metadata: str | None = None,
                           date: str | None = None,
                           description: str | None = None):
        """
        [document_number, name, revision, description, metadata, date]
        """
        if not date:
            date = datetime.datetime.now().isoformat()
        # document
        # table = f"SELECT number FROM Document WHERE name = '{name}';"
        # document_number = self.pull(table)[0]
        # Originator
        # table = f"SELECT number FROM Resource WHERE name = '{originator}';"
        # originator_number = self.pull(table)[0]
        #
        items = [document_number, title, revision, metadata,
                 originator_number, date, description]
        cols = ['document_number', 'title', 'revision',
                'metadata', 'originator_number', 'timestamp', 'description']
        lastrowid = self._push_data(table='DocumentItem', cols=cols, values=items)
        return lastrowid

    def push_document(self, name: str, items: list, originator_number: int) ->int:
        """
        reference : str
        items:list = [name, revision, description, metadata, date]
        """
        date = datetime.datetime.now().isoformat()
        # push documents
        values = [name, originator_number, date]
        cols = ['name', 'originator_number', 'timestamp']
        doc_number = self._push_data(table='Document', cols=cols, values=values)
        #
        # Originator
        # table = f"SELECT number FROM OrgResource WHERE name = '{originator}';"
        # originator_number = self.pull(table)[0]
        #
        # push document items
        rowsid = []
        if isinstance(items[0], list):
            for item in items:
                rowsid.append(self.push_document_item(doc_number, originator_number, *item))
        else:
            rowsid.append(self.push_document_item(doc_number, originator_number, *items))
        #
        return doc_number
    #
    def push_coordinate(self, values: list | tuple | dict | None,
                        coord_system: str = 'cartesian') ->list:
        """
        Pushes a coordinate to the database.

        (x, y, z, system, reference)
        """
        trans_number = None
        newvals, transform, datum = coord_process(values, coord_system=coord_system)
        if  transform:
            cols = list(transform.keys())
            transform = list(transform.values())
            trans_number = self._push_data(table='Transformation',
                                           cols=cols, values=transform)
        #
        cols = list(newvals.keys())
        newvals = list(newvals.values())
        lastrowid = self._push_data(table='Coordinate',
                                    cols=cols, values=newvals)
        return [lastrowid, trans_number, datum]
    #
    def push_cog(self, values: list | tuple | dict | None,
                 coord_system: str = 'cartesian') -> list:
        """
        Pushes cog to the database.

        (x, y, z, system, reference)
        """
        trans_number = None
        (newvals, transform,
         datum) = coord_process(values, coord_system=coord_system)
        if  transform:
            cols = list(transform.keys())
            transform = list(transform.values())
            trans_number = self._push_data(table='Transformation',
                                           cols=cols, values=transform)
        #
        newvals.pop('system')
        newvals.update({'system': 'local'})
        cols = list(newvals.keys())
        vals = list(newvals.values())
        lastrowid = self._push_data(table='CoG',
                                    cols=cols, values=vals)
        #
        if not datum:
            datum = 'equipment'
        #
        return [lastrowid, trans_number,  datum]
    #
    #
    # -----------------------------------
#
class PushGeneral(PushGeneralBasic):
    __slots__ = ['_url', '_db_name']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
    #
    def __call__(self, name:str, values:dict):
        """ """
        return self._push_item(name, values)
    #
    # -----------------------------------
    #
    #def pull_footprint(self, name: str):
    #    """ """
    #    # TODO: quick fix
    #    values = self._pull_data(query='Footprint', timestamp=False)
    #    values = {item[1]: item[0] for item in values}
    #    return values[name]
    #
    # -----------------------------------
    #
    def push_mass(self, values:dict):
        """ """
        #1 / 0
        if isinstance(values, dict):
            newvals, mass_type = mass_process(values)
        else:
            raise IOError(' input data not valid')
        #
        (coord_number,
         trans_number,
         datum_number) = self.push_cog(newvals['cog_number'])
        newvals['cog_number'] = coord_number
        #
        if isinstance(datum_number, int):
            newvals['datum_number'] = datum_number
        elif isinstance(datum_number, str):
            #if datum_number == 'local':
            coord = self.equipment.coordinates
            newvals['datum_number'] = coord.number
        else:
            raise IOError('mass coord ref missing')
        #
        cols = list(newvals.keys())
        newvals = list(newvals.values())
        mass_number = self._push_data(table='Mass', cols=cols,
                                      values=newvals)
        return mass_number, mass_type
    #
    #def push_footprint(self, name:float, description:str, unit: str)->int:
    #    """
    #    """
    #    values = [name, description, unit]
    #    cols = ['name', 'description', 'unit',]
    #    lastrowid = self._push_data(table='Footprint', 
    #                                cols=cols, values=values)
    #    return lastrowid
    #

#
# ---------------------------------
#
class PushItemGeneral(PushGeneral):
    
    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
    #
    # -----------------------------------
    #
    def item(self, name: str, values: tuple | list | dict):
        """
        values: [name, originator, discipline, mass, dimension, footprint,
                location, documents, description, date]
        """
        #1/0
        if isinstance(values, dict):
            date = datetime.datetime.now().isoformat()
            newval = self.push_item(name=name, values=values)
            #
            #
            if equip_number := newval['equipment_number']:
                equip_number = self._push_data(table='ItemEquipment',
                                                    cols=['item_number', 'equipment_number',
                                                          'originator_number', 'timestamp'],
                                                    values=[newval['item_number'], equip_number,
                                                            newval['originator_number'], date])
            #else:
            #    raise IOError('equipment missing')
            #
            if discipline_number := newval['discipline_number']:
                discipline_number = self._push_data(table='ItemDiscipline',
                                                    cols=['item_number', 'discipline_number',
                                                          'originator_number', 'timestamp'],
                                                    values=[newval['item_number'], discipline_number,
                                                            newval['originator_number'], date])                
            #
            #
            if status_number := newval['weight_code_number']:
                status_number = self._push_data(table='ItemStatus',
                                                    cols=['item_number', 'weight_code_number',
                                                          'installed', 'operational', 
                                                          'originator_number', 'timestamp'],
                                                    values=[newval['item_number'], status_number,
                                                            newval['installed'], newval['operational'], 
                                                            newval['originator_number'], date])
            #
            #
            #if installed := newval['installed_code']:
            #    raise NotImplemented('item installed_code')
            #
            # Items's mass
            if isinstance(newval['mass_type'], str):
                mass_number = self._push_data(table='ItemMass',
                                              cols=['item_number', 'mass_type', 'mass_number',
                                                    'originator_number', 'timestamp'],
                                              values=[newval['item_number'],
                                                      newval['mass_type'],
                                                      newval['mass_number'],
                                                      newval['originator_number'],
                                                      date])
            elif isinstance(newval['mass_type'], list|tuple):
                steps = len(newval['mass_type'])
                for idx in range(steps):
                    mass_number = self._push_data(table='ItemMass',
                                                  cols=['item_number', 'mass_type', 'mass_number',
                                                        'originator_number', 'timestamp'],
                                                  values=[newval['item_number'],
                                                          newval['mass_type'][idx],
                                                          newval['mass_number'][idx],
                                                          newval['originator_number'],
                                                          date])                    
        
        else:
            raise IOError(' input data not valid')
        #
        return newval['item_number']
    #
    # -----------------------------------
    #
    def update(self, name: str, values: dict):
        """ """
        date = datetime.datetime.now().isoformat()
        newval = {'name': name, 'footprint_number': 1,
                  'installed_code': None, 'project_number': None,
                  'tag': None, 'serial_number': None, 'mass_type': None,
                  'weight_code_number': None, 'discipline_number': None,
                  'net_allowance': 0.0, 'timestamp': date, 
                  'installed': None, 'operational': None,}
        #
        for key, item in values.items():
            try:
                keyword = get_item_keyword(key)
            except OSError:
                continue
            #
            match keyword:
                case'name':
                    newval['name'] = item
                case'timestamp':
                    newval['timestamp'] = item
                case'discipline':
                    newval['discipline_number'] = item.number
                case'description':
                    newval['description'] = item
                case'remark':
                    newval['remark'] = item
                case 'originator':
                    newval['originator_number'] = item.number
                case 'weight_status':
                    newval['weight_code_number'] = item.number
                case 'installed':
                    newval['installed'] = item                
                case 'operational':
                    newval['operational'] = item              
                case 'net_allowance':
                    newval['net_allowance'] = item
                case 'tag':
                    newval['tag'] = item
                case 'serial_number':
                    newval['serial_number'] = item                
        # second pass
        #1 / 0
        for key, item in values.items():
            try:
                keyword = get_item_keyword(key)
            except OSError:
                continue
            #
            match keyword:        
                case 'documents':
                    number = self.push_document(name=name,
                                                originator_number=newval['originator_number'],
                                                items=item)
                    newval['document_number'] = number
                #
                case 'equipment':
                    if (equip_number := item):
                        try:
                            equip_number = item.number
                        except AttributeError:
                            self.equipment[name] = item
                            item = self.equipment[name]
                            equip_number = item.number
                            #newval['equipment_number'] = self.push_equipment(name, values=item)
                    newval['equipment_number'] = equip_number
                #
                #case 'coordinate':
                #    coord_number, coord_system = self.push_coordinate(item)
                #    newval['coord_number'] = coord_number
                #    newval['coord_trans_number'] = coord_system
                #
                case 'mass':
                    if isinstance(item, dict):
                        number, mass_type = self.push_mass(item)
                        newval['mass_type'] = mass_type
                        newval['mass_number'] = number
                    elif isinstance(item[0], str):
                        number, mass_type = self.push_mass(item)
                        newval['mass_type'] = mass_type
                        newval['mass_number'] = number
                    elif isinstance(item, list|tuple):
                        newval['mass_type'] = []
                        newval['mass_number'] = []
                        for step in item:
                            number, mass_type = self.push_mass(step)
                            newval['mass_type'].append(mass_type)
                            newval['mass_number'].append(number)
                    else:
                        raise IOError(' input data not valid')
        #
        if not newval['mass_type']:
            raise IOError(' Mass data missing')
        #
        return newval
    #
    # -----------------------------------
    #
    def push_item_mass(self, item_number:int,
                       originator_number: int, 
                       date:str, 
                       mass_type:str,
                       mass:float,
                       status: str,
                       CoG:list, 
                       quantity: float,
                       units_quantity: str,
                       net_allowance: float, 
                       ):
        """
        :param mass: [mass, x, y, z, system, reference, description]]
        :param item_number:
        :param mass_type:str (unit, dry, variable, etc.)
        :param date: str (formatted as an ISO-8601)
        :return:
        """
        #
        #if not date:
        #    date = datetime.datetime.now().isoformat()
        # push CoG
        #if not CoG:
        #    CoG = [0.0,0.0,0.0, 'local', 'centroid']
        #coord_number = self.push_coordinate(*CoG)
        # Push mass
        #cols = ['mass', 'coord_number']
        #values = [ mass, coord_number]
        #mass_number = self._push_data(table='Mass', cols=cols, values=values)
        #
        mass_number = self.push_mass(mass, CoG)
        #
        table = f"SELECT number FROM Status WHERE name = '{status}';"
        status_number = self.pull(table)[0]        
        #
        cols = ['item_number', 'mass_type', 'mass_number', 'status_number',
                'quantity', 'units_quantity', 'net_allowance', 
                'timestamp', 'originator_number']
        values = [item_number, mass_type, mass_number, status_number,
                  quantity, units_quantity, net_allowance, 
                  date, originator_number]
        lastrowid = self._push_data(table='ItemMass', cols=cols, values=values)
        #
        return lastrowid
    #
    # -----------------------------------
    #
    def push_item(self, name: str, values: dict):
        """ """
        newval = self.update(name, values)
        item_number = self.item_setup(name, newval)
        newval.update({'item_number': item_number})
        return newval
    #
    # ---------------------------------
    #
    #
    # ---------------------------------
#
# ---------------------------------
#
def get_item_keyword(word_in:str):
    """
    """
    key = {"name": r"\b(name|id)\b",
           "description": r"\b(description)\b",
           "remark": r"\b(remark(s)?)\b",
           "installed_code": r"\b(install(ation|ed)?(_|-|\s*)?(code(_|-|\s*)?)?(status)?)\b",
           "tag": r"\b(tag)\b",
           "discipline": r"\b(discipline)\b",
           "weight_status": r"\b(weight(_|-|\s*)?(code(_|-|\s*)?)?status)\b",
           "serial_number": r"\b(serial(_|-|\s*)?number)\b",
           "originator": r"\b(originator(s)?|user|staff)\b",
           "documents": r"\b(d(ocument(s)?)?|drawing(s)?|background)\b",
           #"gcs": r"\b(g(lobal)?(_|-|\s*)?c(oordinate)?(_|-|\s*)?s(ystem)?)\b",
           #"coordinate": r"\b(coord(inate(s)?)?|location)\b",
           "installed": r"\b(installed)\b",
           "operational": r"\b(operational(_|-|\s*)?(weight|local)?)\b",
           "equipment": r"\b(equipment)\b",
           "mass": r"\b(mass|weight)\b",
           "timestamp": r"\b(timestamp|date)\b",}
    match = find_keyword(word_in, key)
    return match
#
# ---------------------------------