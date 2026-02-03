# Copyright (c) 2009 steelpy
# -----------------------------------------------------------------------
# vector.py
# -----------------------------------------------------------------------
# python stdlib imports
from __future__ import annotations
from array import array
from dataclasses import dataclass
from math import fsum
from operator import add,sub
from copy import deepcopy

# package imports
import numpy as np


# -----------------------------------------------------------------------
@dataclass
class Array:
    """
    A simple Array class.
    """
    __slots__ = ['_data', '_dtype','_labels']

    def __init__(self, dtype:str,
                 values:list|tuple|None=None) -> None:
        """Construct a new Vector object with numeric Cartesian coordinates"""
        if dtype.lower() in ['int32','i']:
            type_flag = 'i'
        elif dtype.lower() in ['int64','l']:
            type_flag = 'l'
        elif dtype.lower() in ['float32','f']:
            type_flag = 'f'
        elif dtype.lower() in ['float64','d']:
            type_flag = 'd'
        else:
            raise Exception(f'dtype {dtype} not supported')
        #
        self._dtype:str = dtype
        if values:
            self._data:array = array(type_flag, values)
            self._labels:list= [x for x in range(len(values))]
        else:
            self._data:array = array(type_flag)
            self._labels:list= []

    def __getitem__(self, name:int|str) -> float:
        """Return the ith Cartesian coordinate of self."""
        index = self._labels.index(name)
        return self._data[index]

    def __setitem__(self, name:str|int,
                    value:int|float) -> None:
        """Construct a new Vector object with numeric Cartesian coordinates"""
        try:
            index = self._labels.index(name)
            self._data.pop(index)
            self._data.insert(index, value)
            #raise IOError(f'item {name} already exists')
        except ValueError:
            self._labels.append(name)
            self._data.append(value)
    #
    def update(self, labels:list, values: Array|list|tuple)->Array|list|tuple:
        """ Change the record at Array with updated values"""
        for x, item in enumerate(labels):
            self.__setitem__(item, values[x])
        return self
    #
    #def __abs__(self) -> float:
    #    """Return the magnitude, that is, the Euclidean norm, of self."""
    #    return (self.dot(self)) ** 0.50


    # Return a string representation of self.
    # def __str__(self) -> str:
    #    return str(self._coords)

    def __repr__(self):
        """Return a string representation of self."""
        args = ', '.join(repr(x) for x in self._data)
        return '[{}]'.format(args)

    def __len__(self) -> int:
        """Return the dimension of self."""
        return len(self._data)
    #
    def __iter__(self):
        """Return an iterator over self."""
        return iter(self._data)
    #
    # ------------------------------------------------
    #
    def __add__(self, other: Array|list|tuple|float|int) -> Array:
        """Return the sum of self and Array object other."""
        if isinstance(other, (int|float)):
            other = [other for _ in self._labels]
        elif not isinstance(other, (Array|list|tuple)):
            raise TypeError("must be a array class")
        #result = [x + y for x, y in zip(self._data, other)]
        result = list(map(add, self._data, other))
        #result = list(map(sum, zip(self._data, other)))
        new = Array(dtype=self._dtype)
        new.update(self._labels, result)
        return new

    def __iadd__(self, other: Array|list|tuple|float|int) -> Array:
        """ """
        #self._data = self.__add__(other)
        new = self.__add__(other)
        self._data = new._data
        return self

    def __sub__(self, other: Array|list|tuple|float|int) -> Array:
        """Return the difference of self and Array object other"""
        if isinstance(other, (int|float)):
            other = [other for _ in self._labels]
        elif not isinstance(other, (Array|list|tuple)):
            raise TypeError("must be a array class")
        #result = [x - y for x, y in zip(self._data, other)]
        result = list(map(sub, self._data, other))
        new = Array(self._dtype)
        new.update(self._labels, result)
        return new

    def __isub__(self, other):
        """ """
        new = self.__sub__(other)
        self._data = new._data
        return self

    def __mul__(self, scalar: float | int) -> Array:
        """Return the product of self and numeric object alpha."""
        if not isinstance(scalar, (float, int)):
            raise TypeError("must be a scalar")
        result = [x * scalar for x in self._data]
        new = Array(self._dtype)
        new.update(self._labels, result)
        return new

    def __imul__(self, scalar: float | int) -> Array:
        """ """
        new = self.__mul__(scalar)
        self._data = new._data
        return self

    def __truediv__(self, scalar: float | int) -> Array:
        """Return the product of self and numeric object alpha."""
        if not isinstance(scalar, (float, int)):
            raise TypeError("must be a scalar")
        result = [x / scalar for x in self._data]
        new = Array(self._dtype)
        new.update(self._labels, result)
        return new

    def __itruediv__(self, scalar: float | int) -> Array:
        """ """
        new = self.__truediv__(scalar)
        self._data = new._data
        return self

    __rmul__ = __mul__
    #
    # ------------------------------------------------
    #
    def to_list(self)->list:
        """ """
        return self._data.tolist()
    #
    def to_tuple(self) -> tuple:
        """ """
        return self._data
    #
    def to_numpy(self, dtype=None)->np.array:
        """ """
        return np.array(self._data.tolist(), dtype=dtype)
    #
    # ------------------------------------------------
    #
    #
    def copy(self):
        """ """
        return deepcopy(self)
    #
    def max(self)->float:
        """return maximum"""
        return max(self._data)
    #
    def min(self)->float:
        """return minimum"""
        return min(self._data)
#
# -----------------------------------------------------------------------
#
@dataclass
class Vector:
    """
    A simple vector class.
    Instances of the Vec class can be constructed from numbers
    >>> xCoords = [1.0, 2.0, 3.0, 4.0]
    >>> yCoords = [5.0, 2.0, 4.0, 1.0]
    >>> x = Vector(xCoords)
    >>> y = Vector(yCoords)
    >>> print(x + y)
    Vec[6.0, 4.0, 7.0, 5.0]
    >>> print(10 * x)
    Vec[10.0, 20.0, 30.0, 40.0]
    >>> print(abs(x))
    5.477225575051661
    >>> print(x.dot(y))
    25.0
    >>> print(abs(x - y))
    5.0990195135927845
    >>> print(x.direction())
    Vec[0.18257418274879456, 0.3651483654975891, 0.547722578048706, 0.7302967309951782]
    """
    __slots__ = ['_coords']

    def __init__(self, a: list[float]) -> None:
        """Construct a new Vector object with numeric Cartesian coordinates
           given in array a."""
        # Make a defensive copy to ensure immutability.
        self._coords: array = array('f', a[:])   # Cartesian coordinates
        # self._n:ClassVar = len(a) # Dimension.

    def __getitem__(self, i) -> float:
        """Return the ith Cartesian coordinate of self."""
        return self._coords[i]

    def __add__(self, other:Vector) -> Vector:
        """Return the sum of self and Vector object other."""
        if not isinstance(other, Vector):
            raise TypeError("must be a vector class")
        result = [x + y for x, y in zip(self._coords, other)]
        return Vector(result)
    
    def __iadd__(self, other:Vector) -> list[float]:
        """ """
        self._coords = self.__add__(other)
        return self

    def __sub__(self, other:Vector) -> Vector:
        """Return the difference of self and Vector object other."""
        result = [x - y for x, y in zip(self._coords, other)]
        return Vector(result)

    def dot(self, other:Vector) -> float:
        """Return the inner product of self and Vector object other."""
        if not isinstance(other, Vector):
            raise TypeError("must be a vector class")
        result = fsum([x * y for x, y in zip(self._coords, other)])
        return result

    def __abs__(self) -> float:
        """Return the magnitude, that is, the Euclidean norm, of self."""
        return (self.dot(self))**0.50

    def direction(self) -> Vector:
        """Return the unit vector of self."""
        return self.__mul__(1.0 / abs(self))

    # Return a string representation of self.
    # def __str__(self) -> str:
    #    return str(self._coords)

    def __repr__(self):
        """Return a string representation of self."""
        args = ', '.join(repr(x) for x in self._coords)
        return 'Vec[{}]'.format(args)

    def __len__(self) -> int:
        """Return the dimension of self."""
        return len(self._coords)

    def __mul__(self, scalar:float|int) -> Vector:
        """Return the product of self and numeric object alpha."""
        if not isinstance(scalar, (float, int)):
            raise TypeError("must be a scalar")
        result = [x * scalar for x in self._coords]
        return Vector(result)
    
    def __truediv__(self, scalar:float|int) -> Vector:
        """Return the product of self and numeric object alpha."""
        if not isinstance(scalar, (float, int)):
            raise TypeError("must be a scalar")
        result = [x / scalar for x in self._coords]
        return Vector(result)
    
    __rmul__ = __mul__
#
# -----------------------------------------------------------------------
# For testing.
# Create and use some Vector objects.


def test():
    import doctest
    doctest.testmod()
#
#
#test()
#
# def main():
#
#    xCoords = [1.0, 2.0, 3.0, 4.0]
#    yCoords = [5.0, 2.0, 4.0, 1.0]
#
#    x = Vector(xCoords)
#    y = Vector(yCoords)
#
#    print('x        = ' + str(x))
#    print('y        = ' + str(y))
#    print('x + y    = ' + str(x + y))
#    print('10x      = ' + str(10 * x))
#    print('|x|      = ' + str(abs(x)))
#    print('<x, y>   = ' + str(x.dot(y)))
#    print('|x - y|  = ' + str(abs(x - y)))
#
if __name__ == '__main__':
    test()
#
# -----------------------------------------------------------------------
#
# python vector.py
# x        = [1.0, 2.0, 3.0, 4.0]
# y        = [5.0, 2.0, 4.0, 1.0]
# x + y    = [6.0, 4.0, 7.0, 5.0]
# 10x      = [10.0, 20.0, 30.0, 40.0]
# |x|      = 5.477225575051661
# <x, y>   = 25.0
# |x - y|  = 5.0990195135927845
#
#import numpy as np
#import numpy.linalg as la
##
#xCoords        = np.array([1.0, -2.0, 3.0, 4.0])
#yCoords        = np.array([5.0, 2.0, 4.0, 1.0])
##
#x = Vector(xCoords)
#print(abs(x))
#print(la.norm(xCoords))
##
#print(xc)
#print(Vector([abs(item) for item in x])/ abs(x))
#print(np.abs(xCoords)/la.norm(xCoords))
#print('---')