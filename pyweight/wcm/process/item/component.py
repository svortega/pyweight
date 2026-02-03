# Copyright (c) 2020 pyweight
#
# Python stdlib imports
#from collections.abc import Mapping
#from dataclasses import dataclass
#from operator import itemgetter


# package imports
from pyweight.utils.sqlwrap.main import GeneralSQL
from pyweight.database.utils.db_utils import PushItemGeneral
from .main import ItemBasic
from .equipment import EquipmentComponentGlobal
#
#import numpy as np
#import pyvista  as pv


# ----------------------------------
#
class ComponentItem(GeneralSQL):
    __slots__ = ['_url', '_component_number',
                 '_item_push'] # '_item_pull',

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
        # self._item_pull = ItemPull(component_number=component_number,
        #                           url=self._url)
        #
        self._item_push = ComponentPush(component_number=component_number,
                                        url=url)
    #
    # -----------------------------------
    #
    def _pull_local(self, item: str = '*') -> list | tuple:
        """
        """
        table = (f"SELECT Item.{item} FROM Item \
                   WHERE component_number = {self._component_number} \
                   AND assembly_number IS NULL;")
        rows = self.pull(table, fetchall=True)
        return rows
    #
    #
    # -----------------------------------
    #
    def __setitem__(self, name: int | str,
                    values: tuple | list | dict | int | str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise IOError(f"Weight item {name} already exist")
        except ValueError:
            self._item_push.item(name, values=values)

    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return ItemBasic(number=number, url=self._url)
        except ValueError:
            raise IndexError(f' Item {name} not valid')
    
#
#
class ComponentPush(PushItemGeneral):
    __slots__ = ['_url', 'equipment', 
                 '_component_number', '_item']

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
        self.equipment =  EquipmentComponentGlobal(component_number, url)
    #
    # -----------------------------------
    #
    def item_setup(self, name: str, newval: dict):
        """ """
        cols =['name', 'component_number',
              'document_number',
              'tag', 'serial_number', 'originator_number',
              'document_number', 'timestamp']
        values =[name, self._component_number,
                newval['document_number'],
                newval['tag'], newval['serial_number'],
                newval['originator_number'],
                newval['document_number'],
                newval['timestamp'],]
        #
        # newval['discipline_number']]
        # cols = list(newval.keys())
        # values = list(newval.values())
        item_number = self._push_data(table='Item',
                                      cols=cols,
                                      values=values)
        return item_number
    #
    # -----------------------------------
    # TODO : better ways to do it
    #def push_equipment(self, name: str, values: dict):
    #    """ """
    #    self.equipment[name] = values
    #    item = self.equipment[name]
    #    return item.number
    #
    # -----------------------------------
    #
#
#
# ----------------------------------