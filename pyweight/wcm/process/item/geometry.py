# Copyright (c) 2020 pyweight
#
# Python stdlib imports
#from collections.abc import Mapping
#import datetime
#import time
from copy import copy
from typing import NamedTuple

from scipy.spatial.transform import rotation

#from pyweight.database.comms import Transformation, FootPrint
# package imports
#from pyweight.utils.sqlwrap.main import SQLdb, GeneralSQL
from pyweight.utils.math.vector import Vector
#
import numpy as np
from scipy.spatial.transform import Rotation as R

#
class Geometry:
    __slots__ = ['_origin']

    def __init__(self, origin: str = 'centroid'):
        """ """
        self._origin = origin
    #
    # -----------------------------------
    #
    def centre(self, coord: list|tuple)->list|tuple:
        """ """
        #
        x, y, z = coord[2:5]
        #
        # TODO: height
        try:
        #if self._height:
            height = self._height * 0.50
        #else:
        except AttributeError:
            height = self._diameter * 0.50
        #
        # adjust box z coordinate
        if self._origin in ['centroid']:
            centre = [x, y, z]
        elif self._origin in ['base']:
            centre = [x, y, z + height]
        elif self._origin in ['top']:
            centre = [x, y, z - height]
        else:
            raise NotImplementedError(f'origin reference: {self._origin}')
        #
        #if coord.transformation:
        #    coord.rotation()
        #
        return centre    
    #
    # -----------------------------------
    #
    def is_zone(self, coord: list | tuple,
                points: list | tuple,
                rotation: list | tuple | None = None):
        """ """
        if rotation is None:
            rotation = [0,0,0]
        return self._bounding(coord,
                              points,
                              rotation)
    #
    # -----------------------------------
    #
    @staticmethod
    def _rotate(X: list|tuple, theta: float, axis='x'):
        """Rotate multidimensional array `X` `theta` rad around axis `axis`"""
        c, s = np.cos(theta), np.sin(theta)
        if axis in ['x']:
            return np.dot(X, np.array([
                [1., 0, 0],
                [0, c, -s],
                [0, s, c]
            ]))
        elif axis in ['y']:
            return np.dot(X, np.array([
                [c, 0, -s],
                [0, 1, 0],
                [s, 0, c]
            ]))
        elif axis in ['z']:
            return np.dot(X, np.array([
                [c, -s, 0],
                [s, c, 0],
                [0, 0, 1.],
            ]))
        else:
            raise ValueError(f'axis: {axis}')
    # 
    @staticmethod
    def transform_matrix(angles:list|tuple):
                        #projection:list|tuple|None=None):
        """Rotation matrix"""
        #from scipy.spatial.transform import Rotation as R
        r = R.from_euler('xyz', angles, degrees=False)
        return r
    #
    def unitvec(self, phi:float, theta:float, alpha:float,
                up:str='z'):
        """ Z up """
        if up in ['z']:
            vector = [0, 0, 1]
        elif up in ['y']:
            vector = [0, 1, 0]
        elif up in ['x']:
            vector = [1, 0, 0]
        else:
            raise ValueError(f'up: {up}')
        #
        vector = self._rotate(X=vector, theta=theta, axis='x')
        vector = self._rotate(X=vector, theta=phi, axis='y')
        vector = self._rotate(X=vector, theta=alpha, axis='z')
        #
        #rotation = R.from_rotvec([theta, phi, alpha])
        #
        return vector    
#
#
class Box(Geometry):
    """ """
    __slots__ = ['_length', '_width', '_height',
                 '_origin']
    def __init__(self, length: float, width: float, height: float,
                 origin: str = 'centroid'):
        """ """
        super().__init__(origin=origin)
        self._length = length
        self._width = width
        self._height = height
        #self._origin = origin
    #
    #
    # -----------------------------------
    #
    #@property
    #def coordinates(self):
    #    """ """
    #    return self._coord
    #
    #@coordinates.setter
    #def coordinates(self, coord: list|tuple):
    #    """ """
    #    self._coord = coord
    #
    # -----------------------------------
    #
    @property
    def centroid(self):
        """
        Compute the centroid of the item case.

        Returns
        -------
        centroid: tuple
            The (x, y, z) coordinates of the centroid.
        """
        centroid = [self._length * 0.50, self._width * 0.50, self._height * 0.50]
        return centroid
    #
    def _bounding(self, coord:list|tuple, points: list | tuple,
                  rotation:list|tuple):
        """
        Compute a bounding_box filter on the given points

        Parameters
        ----------
        points: (n,3) array
            The array containing all the points' coordinates. Expected format:
                array([
                    [x1,y1,z1],
                    ...,
                    [xn,yn,zn]])

        min_i, max_i: float
            The bounding box limits for each coordinate. If some limits are missing,
            the default values are-infinite for the min_i and infinite for the max_i.

        Returns
        -------
        bb_filter : boolean array
            The boolean mask indicating wherever a point should be kept or not.
            The size of the boolean mask will be the same as the number of given points.

        """
        #
        corner_points = self.box_corner_points(centre=coord,
                                               rot=rotation)
        #
        min_x, min_y, min_z = corner_points[0]
        max_x, max_y, max_z = corner_points[1]
        #
        bound_x = np.logical_and(points[:, 0] > min_x, points[:, 0] < max_x)
        bound_y = np.logical_and(points[:, 1] > min_y, points[:, 1] < max_y)
        bound_z = np.logical_and(points[:, 2] > min_z, points[:, 2] < max_z)

        bb_filter = np.logical_and(np.logical_and(bound_x, bound_y), bound_z)
        # 
        return bb_filter
    #
    def box_corner_points(self, centre:list|tuple,
                          rot:list|tuple):
        """
        """
        #coord = self.coordinates
        centroid = self.centroid

        if self._origin in ['centroid']:
            corners = [[-centroid[0], -centroid[1], - centroid[2]],
                       [centroid[0], centroid[1], centroid[2]]]
        elif self._origin in ['base']:
            corners = [[-centroid[0], -centroid[1], 0],
                       [centroid[0], centroid[1], 2 * centroid[2]]]
        elif self._origin in ['top']:
            corners = [[-centroid[0], -centroid[1], - 2 * centroid[2]],
                       [centroid[0], centroid[1], 0.0]]
        else:
            raise NotImplementedError(f'origin reference: {self._origin}')
        #
        # size.orientation
        #rot = self.transformation.rotation
        #centre = coord[1:4] #[coord.x, coord.y, coord.z]
        #corner_points = bbox_rotate(corners, angle, centre)
        corner_points = self.rotate_box(corners,
                                        centre=centre,
                                        angle_x=rot[0],
                                        angle_y=rot[1],
                                        angle_z=rot[2])
        #
        xmin = corner_points[:, 0].min()
        xmax = corner_points[:, 0].max()
        ymin = corner_points[:, 1].min()
        ymax = corner_points[:, 1].max()
        zmin = corner_points[:, 2].min()
        zmax = corner_points[:, 2].max()
        #
        # return corner_points
        return np.array([[xmin, ymin, zmin], [xmax, ymax, zmax]])
    #
    @staticmethod
    def rotate_box(bbox_in: list,
                   angle_x: float, angle_y: float, angle_z: float,
                   centre: list | tuple):
        """
        """
        #
        cmin, rmin, zmin = bbox_in[0]
        cmax, rmax, zmax = bbox_in[1]

        # bounding box corners in homogeneous coordinates
        xyzu_in = np.array(([[cmin, cmax],
                             [rmin, rmax],
                             [zmin, zmax],
                             [1, 1]]))

        # translate centre to origin
        cc, cr, cz = centre

        # rotation about the x-axis
        theta = np.deg2rad(angle_x)
        rmat_x = np.eye(4)
        rmat_x[1:3, 1:3] = np.array([[np.cos(theta), -np.sin(theta)],
                                     [np.sin(theta), np.cos(theta)]])

        # rotation about the y-axis
        theta = np.deg2rad(angle_y)
        rmat_y = np.eye(4)
        rmat_y[[0, 0, 2, 2], [0, 2, 0, 2]] = (np.cos(theta), np.sin(theta),
                                              -np.sin(theta), np.cos(theta))

        # rotation about the z-axis
        theta = np.deg2rad(angle_z)
        rmat_z = np.eye(4)
        rmat_z[:2, :2] = np.array([[np.cos(theta), -np.sin(theta)],
                                   [np.sin(theta), np.cos(theta)]])

        # translate from origin back to centre
        ori2cent = np.eye(4)
        ori2cent[:3, 3] = cc, cr, cz

        # Translation
        smatrix = np.eye(4)

        # combine transformations (rightmost matrix is applied first)
        tform = ori2cent @ rmat_x @ rmat_y @ rmat_z @ smatrix
        xyzu_out = tform @ xyzu_in
        c, r, z = xyzu_out[:3]
        #
        return np.array([[c[0], r[0], z[0]], [c[1], r[1], z[1]]])
    #
    def __str__(self) -> str:
        #step = " "
        return "{:<16d} {:13s} {: 12.5f} {: 12.5f} {: 12.5f}\n" \
                   .format('Box', self._length, self._width, self._height)
    #
    # -----------------------------------
    # Plotting
    #    
    def _vista(self, coord: list|tuple, 
               rotation: list | tuple ):
        """ """
        import pyvista  as pv
        #
        centre = self.centre(coord)
        #
        mesh = pv.Cube(center=centre,
                       x_length=self._length,
                       y_length=self._width,
                       z_length=self._height)
        #angle = np.degrees(size.orientation)
        #mesh = mesh.rotate_z(angle,
        #                     point = axes.origin,
        #                     inplace=False)
        Tmatrix = self.transform_matrix(rotation)
        transform = pv.Transform().rotate(Tmatrix.as_matrix(),
                                          point=centre)
        #print(transform)
        mesh = mesh.transform(transform, inplace=False)
        return mesh
    #
    #
#
#
class Cylinder(Geometry):
    """ """
    __slots__ = ['_diameter', '_height', '_origin']
    def __init__(self, diameter: float, height: float,
                 origin: str = 'centroid'):
        """ """
        super().__init__(origin=origin)
        self._diameter = diameter
        self._height = height
        #self._origin = origin
    #
    #
    # -----------------------------------    
    #
    def get_vector(self, coord: list|tuple,
                   rotation: list|tuple, 
                   up: str = 'z'):
        """ """
        height = self._height
        if self._origin == 'top':
            height *= -1
        elif self._origin == 'centroid':
            coord = [item - height
                     for item in coord]
            #height *= 0.50
        #
        coord = list(coord)
        vector = copy(coord)
        if up in ['z']:
            #vector = [0, 0, 1]
            vector[2] += height
        elif up in ['y']:
            #vector = [0, 1, 0]
            vector[1] += height
        elif up in ['x']:
            #vector = [1, 0, 0]
            vector[0] += height
        else:
            raise ValueError(f'up: {up}')
        #
        theta, phi, alpha = rotation
        coord = self._rotate(X=coord, theta=theta, axis='x')
        coord = self._rotate(X=coord, theta=phi, axis='y')
        coord = self._rotate(X=coord, theta=alpha, axis='z')
        #
        vector = self._rotate(X=vector, theta=theta, axis='x')
        vector = self._rotate(X=vector, theta=phi, axis='y')
        vector = self._rotate(X=vector, theta=alpha, axis='z')        
        #
        return Vector(coord), Vector(vector)
    #
    def _bounding(self, coord: list, point: list,
                  rotation:list|tuple) -> bool:
        """ """
        point = Vector(point[0])
        radius = self._diameter * 0.50
        # First condition: distance from axis
        #cylinder_direction: Vector = cylinder.end - cylinder.start
        start, end = self.get_vector(coord, rotation)
        cylinder_direction = end - start
        #
        abs_cylinder_direction = abs(cylinder_direction)
        if abs_cylinder_direction == 0:
            # Empty cylinder. We also have to avoid a divide-by-zero below
            return [False]
        #
        distance_from_axis = Vector(np.cross(a=cylinder_direction,
                                             b=(point - start)))
        distance_from_axis =  abs(distance_from_axis) / abs(cylinder_direction)
        
        if distance_from_axis > radius:
            return [False]

        # Second condition: point must lie below the top plane.
        # Third condition: point must lie above the bottom plane

        # We construct planes with normals pointing out of the cylinder at both
        # ends, and exclude points that are outside ("above") either plane.

        start_plane = plane(start, -cylinder_direction)
        if self.point_is_above_plane(point, start_plane):
            return [False]

        end_plane = plane(end, cylinder_direction)
        if self.point_is_above_plane(point, end_plane):
            return [False]

        return [True]
    #
    #
    def point_is_above_plane(self, point: list, plane) -> bool:
        """
        Returns True if `point` is above the plane — that is on the side
        of the plane which is in the direction of the plane `normal`.
        """
        # See https://math.stackexchange.com/a/2998886/78071
        test = self.dot_product((point - plane.origin), plane.normal) 
        a = (point - plane.origin)
        b = a.dot(plane.normal)
        1 / 0
        return b > 0
        #return self.dot_product((point - plane.origin), plane.normal) > 0
    #
    #def cross_product(self, a: list, b: list) -> Vector:
    #    v1 = [a[1] * b[2] - a[2] * b[1],
    #          a[2] * b[0] - a[0] * b[2],
    #          a[0] * b[1] - a[1] * b[0]]
    #    v1 = Vector(v1)
    #    v2 = np.cross(a, b)
    #    return v1
    #
    def dot_product(self, a: list, b: list) -> float:
        return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
    #
    #
    # -----------------------------------
    #
    def __str__(self) -> str:
        #step = " "
        if self.shape in ['sphere']:
            return "{:<16d} {:13s} {: 12.5f}\n" \
                   .format(self.number, self.shape, self.diameter)
        else:
            return "{:<16d} {:13s} {: 12.5f} {: 12.5f} {: 12.5f}\n" \
                   .format(self.number, self.shape,
                           self.length, self.width, self.height, self.diameter)
    #
    #
    # -----------------------------------    
    # Plotting
    #    
    def _vista(self, coord: list|tuple, 
               rotation: list | tuple ):
        """ """
        import pyvista  as pv
        #
        centre = self.centre(coord)
        #
        radius = self._diameter * 0.50
        univec = self.unitvec(phi=rotation[0],
                              theta=rotation[1],
                              alpha=rotation[2])
        #direction = Tmatrix.as_rotvec(degrees=False)
        #direction = [0, 0, 1] #TODO: univect
        mesh = pv.Cylinder(center=centre,
                                   direction=univec,
                                   radius=radius,
                                   height=self._height)
        return mesh
    #
    #
#
#
class Sphere(Geometry):
    """ """
    __slots__ = ['_diameter','_origin']

    def __init__(self, diameter: float,
                 origin: str = 'centroid'):
        """ """
        super().__init__(origin=origin)
        self._diameter = diameter
        #self._origin = origin
    #
    #
    def _bounding(self, coord: list, point: list,
                  rotation:list|tuple) -> bool:
        """ """
        radius = self._diameter * 0.50
        #
        vector = Vector(point) - Vector(coord)
        direction = abs(vector)
        if direction > radius:
            return [False]
        return [True]
    #
    #
    def __str__(self) -> str:
        #step = " "
        return "{:<16d} {:13s} {: 12.5f}\n" \
                   .format(self.number, self.shape, self.diameter)
    #
    # -----------------------------------    
    # Plotting
    #
    def _vista(self, coord: list|tuple, 
               rotation: list | tuple ):
        """ """
        import pyvista  as pv
        #
        centre = self.centre(coord)
        #
        radius = self._diameter * 0.50
        mesh = pv.Sphere(radius=radius,
                         center=centre)
        return mesh
#
# -----------------------------------
#
class plane(NamedTuple):
    """
        A plane defined by a point on the plane, `origin`, and
        a `normal` vector to the plane.
    """
    origin: Vector
    normal: Vector
#
#class cylinder(NamedTuple):
#    """
#        A plane defined by a point on the plane, `origin`, and
#        a `normal` vector to the plane.
#    """
#    start: Vector
#    end: Vector
#    radius: float
#
# -----------------------------------
#
class FootPrint(NamedTuple):
    """ Cartesian coordinate system"""
    number: int
    name: str | int
    description:str
    #unit: str
    #timestamp: str| None = None
    #user: str | None = None
    #description: str | None = None
    #
    # ----------------------------------
    #
    def __str__(self) -> str:
        #step = " "
        return "{:<16d} {:13s} {:13s}\n" \
               .format(self.number, self.name, str(self.description))
#
#
class Transformation(NamedTuple):
    """ """
    number: int
    sx: float
    sy: float
    sz: float
    #
    rx: float
    ry: float
    rz: float
    #
    tx: float
    ty: float
    tz: float
    #
    #system:str
    #
    @property
    def scale(self):
        """ """
        return [self.sx, self.sy, self.sz]
    #
    @property
    def rotation(self):
        """ """
        return [self.rx, self.ry, self.rz]
    #
    @property
    def translate(self):
        """ """
        return [self.tx, self.ty, self.tz]
#
class ShapeItem(NamedTuple):
    """ Cartesian coordinate system"""
    number: int
    type: str
    geometry: Box|Cylinder|Sphere
    #length: float | None
    #width: float | None
    #height: float | None
    #diameter: float | None
    #origin:str
    transformation:Transformation
    #timestamp: str
    footprint: FootPrint | None
    #
    # ----------------------------------
    #
    def __str__(self) -> str:
        """ """
        #step = " "
        1/0
        if self.shape in ['sphere']:
            return "{:<16d} {:13s} {: 12.5f}\n" \
                   .format(self.number, self.shape, self.diameter)
        else:
            return "{:<16d} {:13s} {: 12.5f} {: 12.5f} {: 12.5f}\n" \
                   .format(self.number, self.shape,
                           self.length, self.width, self.height, self.diameter)
