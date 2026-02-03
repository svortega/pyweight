# Copyright (c) 2020 pyweight
#
# Python stdlib imports
#from collections.abc import Mapping
#from dataclasses import dataclass
#import datetime
#from operator import itemgetter
#from operator import sub


# package imports
from pyweight.wcm.process.item.equipment import EquipmentItem
#from pyweight.utils.sqlwrap.main import GeneralSQL, SQLdb
from pyweight.database.process.db_read import WCDB_read


# ----------------------------------
#
#
class ItemToolBasic(WCDB_read):
    __slots__ = ['_url']
    
    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
    #
    # ----------------------------------
    #
    def pull_coordinate(self, number:list):
        """
        """
        #
        if isinstance(number[0], list):
            for row in number:
                output = []
                output.append(self._coord_system(number=row[2],
                                                 transformation = row[3],
                                                 datum=row[-1]))
            return output
        else:
            return self._coord_system(number=number[2],
                                      transformation = number[3],
                                      datum=number[-1])
    #
    def pull_coordinate_item(self, number:int|None=None):
        """
        """
        #
        item = self._pull_data(query='ItemEquipment',
                               item='item_number',
                               number=number,
                               timestamp=False)
        #
        rows = self._pull_data(query='EquipmentPosition',
                               item='equipment_number',
                               number=item[2],
                               timestamp=False)
        #
        #if number:
        #    return self._coord_system(number=rows[2],
        #                              transformation = rows[3],
        #                              datum=rows[-1])
        #else:
        #    output = []
        #    for row in rows:
        #        output.append(self._coord_system(number=row[2],
        #                                         transformation = row[3],
        #                                         datum=row[-1]))
        #    return output
        return self.pull_coordinate(rows)
    #
    #
    def pull_mass(self, number:list[int]):
        """"""
        #rows = self._pull_data(query='ItemMass',
        #                       item='item_number',
        #                       number=number,
        #                       fetchall = True,
        #                       timestamp=False)
        #
        weight = {}
        for row in number:
            weight[row[2]] = self._mass(number=row[3],
                                        mass_type=row[2],
                                        timestamp=row[5])
            #mass = self._pull_data(query='Mass',
            #                       number=row[3],
            #                       timestamp=False)
            #coord = self._pull_data(query='CoG',
            #                        number=mass[-1],
            #                        timestamp=False)
            #CoG = Coordinates(*coord, row[-1])
            #CoG = self._cog(number=mass[-1])
            # TODO: mass_type should be a tuple
            #user = self._pull_data(query='Resource', number=row[8], timestamp=False)
            #status = self._pull_data(query='Status', number=row[4], timestamp=False)
            #weight[row[2]] = Mass(number=row[0],
            #                      mass_type=row[2],
            #                      unit=mass[1],
            #                      quantity=mass[2],
            #                      net=mass[3],
            #                      net_allowance=mass[4],
            #                      #weight=mass[1],
            #                      CoG=CoG,
            #                      timestamp=row[5],
            #                      )
        #
        #weight = dict_to_namedtuple(weight)
        return weight
    #
    def pull_mass_item(self, number:int):
        """"""
        rows = self._pull_data(query='ItemMass',
                               item='item_number',
                               number=number,
                               fetchall = True,
                               timestamp=False)
        #
        #weight = {}
        #for row in rows:
        #    mass = self._pull_data(query='Mass',
        #                           number=row[3],
        #                           timestamp=False)
        #    coord = self._pull_data(query='CoG',
        #                            number=mass[-1],
        #                            timestamp=False)
        #    CoG = Coordinates(*coord, row[-1])
        #    # TODO: mass_type should be a tuple
        #    #user = self._pull_data(query='Resource', number=row[8], timestamp=False)
        #    #status = self._pull_data(query='Status', number=row[4], timestamp=False)
        #    weight[row[2]] = Mass(number=row[0],
        #                          mass_type=row[2],
        #                          unit=mass[1],
        #                          quantity=mass[2],
        #                          net=mass[3],
        #                          net_allowance=mass[4],
        #                          #weight=mass[1],
        #                          CoG=CoG,
        #                          timestamp=row[5],
        #                          )
        #
        weight = self.pull_mass(rows)
        return weight
    #
    # ----------------------------------
    #
    @property
    def equipment(self):
        """ """
        table = (f"SELECT * FROM ItemEquipment \
                  WHERE item_number = {self.number};")
        # [number, item_number, equipment_number, docs, time]
        data = self.pull(table)
        return  EquipmentItem(number=data[2], url=self._url)
    #
    #
    @property
    def coordinates(self):
        """"""
        return self.pull_coordinate_item(self.number)
    #
    @property
    def mass(self):
        """"""
        return self.pull_mass_item(self.number)
    #
    #
    # ----------------------------------
    #