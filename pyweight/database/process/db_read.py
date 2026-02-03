# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
#import os


# package imports
from pyweight.utils.sqlwrap.main import SQL_basic, GeneralSQL
from pyweight.database.utils.comms import (Coordinates, CoordSystem,
                                           AssetComponent, AssetAssembly,
                                           ResourceOrg, OrganizationItem,
                                           PersonnelItem, AssetOrg, Mass)
from pyweight.wcm.process.item.geometry import Transformation, FootPrint

from scipy.spatial.transform import Rotation as R


#
# -----------------------------------
#
class DB_pull:
    #__slots__ = ['_url', '_db_name']
    #def __init__(self, url: str):
    #    """
    #    """
    #    super().__init__(url=url)
    # 
    #
    # -----------------------------------
    #
    # -----------------------------------
    #
    def _pull_component(self, number:int):
        """ """
        table = f"SELECT AssetComponent.* \
                FROM AssetComponent \
                INNER JOIN Asset ON Asset.number = AssetComponent.asset_number\
                WHERE AssetComponent.number = {number};"
                #AND AssetComponent.asset_number = Asset.number;"
        data = self.pull(table, fetchall=False)
        return data
    #
    def _pull_document(self, number: int | None=None):
        """
        """
        #rows = self._pull_data(query='Document',
        #                       number=number,
        #                       timestamp=False)
        items = self._pull_data(query='DocumentItem',
                                number=number,
                                item='document_number',
                                fetchall=True)
        return items
    #
    def _pull_industry(self, number: int):
        """ """
        rows = self._pull_data(query='Industry',
                               number=number,
                               fetchall=False,
                               timestamp=False)
        return rows
    #
    def _pull_branch(self, number: int):
        """ """
        rows = self._pull_data(query='Branch',
                               number=number,
                               fetchall=False,
                               timestamp=False)
        return rows
    #
    def _pull_project(self, number: int | None = None):
        """
        """
        items = self._pull_data(query='Project', 
                                 number=number)
        return items
    #
    def _pull_org_staff(self, number:int):
        """ """
        items = self._pull_data(query='OrganizationStaff',
                                number=number, 
                                timestamp=False)
        return items
    #
    # -----------------------------------
    #
    #
    def _asset(self, number:int):
        """ """
        table = f"SELECT Asset.*, \
                        AssetOrganization.organization_number\
                    FROM Asset \
                    INNER JOIN AssetOrganization ON Asset.number = AssetOrganization.asset_number\
                    WHERE Asset.number = {number};"
                #AND AssetOrganization.asset_number = Asset.number;"
        #1/0
        data = self.pull(table, fetchall=False)
        coord = self._coordinate(number=data[2])
        #
        if (staff := data[3]):
            staff = self._staff_org(number=staff)        
        #
        if (docs := data[4]):
            docs = self._pull_document(number=docs)
        #
        timestamp = data[5]
        description = data[6]
        org = self._organization(data[-1])
        #
        return AssetOrg(number=data[0],
                        name=data[1],
                        organization=org,
                        coordinates=coord,
                        originator=staff, 
                        document=docs, 
                        timestamp=timestamp,
                        description=description, 
                        )
    #
    def _assembly(self, number: int):
        """
        """
        table = f"SELECT Asset.name, AssetComponent.name, AssetAssembly.* \
                    FROM AssetAssembly\
                    INNER JOIN AssetComponent ON AssetComponent.number = AssetAssembly.component_number\
                    INNER JOIN Asset ON Asset.number = AssetComponent.asset_number\
                    WHERE AssetAssembly.number = {number};"
                    #    AND AssetAssembly.component_number = AssetComponent.number;"
        row = self.pull(table, fetchall=False)
        # resource
        if resource := row[6]:
            resource = self._staff_org(number=row[6])
        # docs
        if docs := row[7]:
            docs = self._pull_document(number=row[7])
        # FIXME : item
        #
        return AssetAssembly(number=row[2], 
                             name=row[3], 
                             asset=row[0], 
                             component=row[1], 
                             item=row[5], 
                             originator=resource, 
                             document=docs, 
                             timestamp=row[8])
    #
    def _component(self, number:int):
        """ """
        group = self._pull_component(number)
        #
        asset = self._asset(number=group[2])
        coord = self._coordinate(number=group[3])
        #
        if (staff := group[7]):
            staff = self._staff_org(number=staff)
        #
        if (docs := group[8]):
            docs = self._pull_document(number=docs)
        #
        return AssetComponent(number=group[0],
                              name=group[1],
                              asset=asset,
                              coordinates=coord,
                              design=group[4],
                              build_year=group[5],
                              fabrication_yard=group[6],
                              originator=staff,
                              document=docs,
                              timestamp=group[-2],
                              description=group[-1],
                              )
    #
    # -----------------------------------
    #
    #
    # -----------------------------------
    #
    #
    # -----------------------------------
    #
    # -----------------------------------
    #
    #
    #
    def _transformation(self, number: int):
        """ """
        rows = self._pull_data(query='Transformation',
                               #item='item_number',
                               number=number,
                               timestamp=False)
        return Transformation._make(rows)
    #
    @staticmethod
    def _rotation(vector: list | tuple, data):
        """ """
        (sx, sy, sz,
         rx, ry, rz,
         tx, ty, tz) = data
        #
        # Create a rotation object
        rotation = R.from_rotvec([rx, ry, rz])
        # Rotate the point
        rotated_point = rotation.apply(vector)
        return rotated_point.tolist()
    #
    # -----------------------------------
    #
    def _organization(self, number: int | None=None):
        """
        """
        items = self._pull_data(query='Organization',
                                number=number,
                                timestamp=False)
        return OrganizationItem._make(items)
    #
    def _personnel(self, number: int | None=None):
        """
        Personnel item data
        """
        items = self._pull_data(query='Personnel',
                                number=number,
                                timestamp=False)
        return PersonnelItem._make(items)
    #
    def _staff_org(self, number: int):
        """
        Organization's staff
        """
        rows = self._pull_org_staff(number=number)
        staff = self._personnel(number=rows[2])
        org = self._organization(number=rows[3])
        #
        return ResourceOrg(number=rows[0],
                           name=rows[1],
                           personnel=staff,
                           organization=org[1],
                           email=rows[4],
                           timestamp=rows[-1])
    #
    # -----------------------------------
    #
    def _footprint(self, number: int):
        """ """
        values = self._pull_data(query='Footprint',
                                 number=number,
                                 timestamp=False)
        return FootPrint._make(values)
    #
    # -----------------------------------
    #
    def _coord(self, coord:list|tuple,
               transformation: int|None,
               datum: int|None):
        """ """
        number = coord[0]
        # transform node coordinates
        if trans := transformation:
            trans = self._transformation(number=trans)
            coord[2:5] = self._rotation(coord[2:5],
                                        trans[1:])
        #
        # convert from local to global
        # TODO: Does datum need to be rotated?
        gcoord = coord[:5]
        if datum:
            gcoord = self._coordinate(number=datum)
            gcoord = list(gcoord[:5])
            gcoord[2] += coord[2]
            gcoord[3] += coord[3]
            gcoord[4] += coord[4]
        #
        coord = Coordinates(*coord)
        gcoord = Coordinates(*gcoord)
        return CoordSystem(number=number,
                           datum=datum,
                           Local=coord,
                           Global=gcoord)
    #
    def _coord_system(self, number: int,
                      transformation: int|None,
                      datum: int|None)->CoordSystem:
        """
        Return coord in local and global system
        """
        coord = list(self._pull_data(query='Coordinate',
                                     number=number,
                                     timestamp=False))
        return self._coord(coord, transformation, datum)
    #
    def _coordinate(self, number: int,
                    transformation: int|None = None)->Coordinates:
        """
        """
        coord = self._pull_data(query='Coordinate',
                                number=number,
                                timestamp=False)
        # transform node coordinates
        if (trans := transformation):
            trans = self._transformation(number=trans)
            coord[2:5] = self._rotation(coord[2:5], trans[1:])
        return Coordinates(*coord)
    #
    # -----------------------------------
    #
    def _cog(self, number: int,
             transformation: int|None = None,
             datum: int|None=None)->CoordSystem:
        """
        """
        coord = self._pull_data(query='CoG',
                                number=number,
                                timestamp=False)
        return self._coord(coord,
                           transformation,
                           datum)
    #
    def _mass(self, number: int, mass_type:str,
              timestamp:str|None=None)-> Mass:
        """ """
        mass = self._pull_data(query='Mass',
                               number=number,
                               timestamp=False)
        #
        CoG = self._cog(number=mass[-2], datum=mass[-1])
        # TODO: mass_type should be a tuple
        #user = self._pull_data(query='Resource', number=row[8], timestamp=False)
        #status = self._pull_data(query='Status', number=row[4], timestamp=False)
        return Mass(number=number,
                    mass_type=mass_type,
                    unit=mass[1],
                    quantity=mass[2],
                    net=mass[3],
                    net_allowance=mass[4],
                    CoG=CoG.Global, # TODO : global system?
                    timestamp=timestamp,
                    )
    #
    # -----------------------------------
    #
#
# -----------------------------------
#
class WCDB_read(SQL_basic, DB_pull):
    __slots__ = ['_url', 'db', 
                 'builder', '_system']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
#
class WCDB_readmap(GeneralSQL, DB_pull):
    __slots__ = ['_url', 'db', 'builder']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)

    #
#
# -----------------------------------
#
#def get_output(number:int, rows:list, item):
#    """"""
#    if number:
#        output = item(*rows)
#    else:
#        output = []
#        for row in rows:
#            output.append(item(*rows))
#    return output    
##
#def dict_to_namedtuple(d):
#    return namedtuple('GenericDict', d.keys())(**d)
#

