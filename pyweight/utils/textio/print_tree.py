# Copyright (c) 2020 pyweight
#
# Python stdlib imports
from __future__ import annotations
from collections import defaultdict
from dataclasses import dataclass
#from typing import NamedTuple
#from functools import reduce
from operator import itemgetter #getitem, 
from itertools import groupby

# package imports
#

#
#
class Tree:
    __slots__ = ['_url']
    
    def __init__(self):
        pass
    #
    def group(self, df, node_name: str):
        """ """
        new = df.select(['project', 'asset', 'component',
                         'group', 'level', 'group_predecessor'])
        groups = new.group_by(['project', 'asset'])
        #
        step = defaultdict(dict)
        for item in groups:
            project = item[0][0]
            asset = item[0][1]
            subgroup = item[1].group_by(['component'])
            step[project].update({asset:{}})
            for item2 in subgroup:
                component = item2[0][0]
                #print(item2[0][0])
                yy = item2[1].to_dict(as_series=False)
                xx1 = zip(yy['level'],
                          yy['group_predecessor'],
                          yy['group'])
                xx1 = sorted(xx1, key=itemgetter(0))
                #
                xx2 = {k: set([tup[1] for tup in g])
                       for k,g in groupby(xx1, lambda x: x[0])}                
                #
                xx3 = {k: [tup[2] for tup in g]
                       for k,g in groupby(xx1, lambda x: x[1])}                
                #
                xx5 = [{tup: xx3[tup] for tup in g}
                       for k, g in xx2.items()]
                #
                steps = len(xx5) - 1
                newgroup = {}
                for i in range(steps, -2, -1):
                    for k, g in xx5[i-1].items():
                        newgroup[k] = {gstep: {} for gstep in g}
                        for gstep in g:
                            try:
                                newgroup[k].update({gstep: newgroup[gstep]})
                            except KeyError:
                                try:
                                    newgroup[k].update({gstep: xx5[i][gstep]})
                                except KeyError:
                                    continue
                #
                #
                step[project][asset].update({component:newgroup['--']})
        #
        tree_root = dict_to_tree(step, node_name)
        #printTree(tree_root)
        return TreeGroup(tree_root)
    #
    def assembly(self, df, node_name: str):
        """ """
        1 / 0
        new = df.select(['project', 'asset',
                         'component', 'assembly',
                         'item',
                         'group', 'level', 'group_predecessor'])
        groups = new.group_by(['project', 'asset'])
        #
        step = defaultdict(dict)
        #
        for item in groups:
            project = item[0][0]
            asset = item[0][1]
            #component = item[0][2]
            print(project, asset)
            subgroup = item[1].group_by(['component', 'assembly'])
            step[project].update({asset:{}})
            for item2 in subgroup:
                component = item2[0][0]
                zone = item2[0][1]
                print(zone)
                yy = item2[1].to_dict(as_series=False)
                xx1 = zip(yy['level'],
                          yy['group_predecessor'],
                          yy['group'],
                          yy['item'])

                xx1 = sorted(xx1, key=itemgetter(0))
                #
                xx2 = {k: set([tup[1] for tup in g])
                       for k,g in groupby(xx1, lambda x: x[0])}
                #
                xx3 = {k: set([tup[2] for tup in g])
                       for k,g in groupby(xx1, lambda x: x[1])}
                #
                xx4 = {k: [tup[3] for tup in g]
                       for k,g in groupby(xx1, lambda x: x[2])}
                #
                xx6 = {k: {tup: xx4[tup] for tup in g}
                        for k, g in xx3.items()}
                #
                xx5 = [{tup: xx6[tup] for tup in g}
                       for k, g in xx2.items()]
                #
                steps = len(xx5) - 1
                newgroup = {}
                #newgroup = defaultdict(dict)
                for i in range(steps, -2, -1):
                    for k, g in xx5[i - 1].items():
                        newgroup[k] = {gstep: {} for gstep in g}
                        for gstep in g:
                            try:
                                newgroup[k].update({gstep: newgroup[gstep]})
                            except KeyError:
                                try:
                                    if isinstance(xx5[i][gstep], dict):
                                        newgroup[gstep].update({xx5[i][gstep]})
                                    else:
                                        newgroup[k].update({gstep: xx5[i][gstep]})
                                except KeyError:
                                    print(k, i, gstep)
                                    continue
                #
                #1/0
                #
                step[project][asset].update({component: newgroup['--']})
        #
        tree_root = dict_to_tree(step, node_name)
        #printTree(tree_root)
        return TreeGroup(tree_root)
    #
    def asset(self, df, node_name: str):
        """ """
        new = df.select(['asset', 'component', 'assembly'])
        assets = new.group_by(['asset', 'component'])
        #
        step = defaultdict(dict)
        for item in assets:
            asset = item[0][0]
            component = item[0][1]
            yy = item[1].to_dict(as_series=False)
            xx1 = zip(yy['asset'],
                      yy['component'],
                      yy['assembly'])
            #
            xx2 = {k: set([tup[1] for tup in g])
                   for k,g in groupby(xx1, lambda x: x[0])}                
            #
            xx1 = zip(yy['asset'],
                      yy['component'],
                      yy['assembly'])            
            xx3 = {k: [tup[2] for tup in g]
                   for k,g in groupby(xx1, lambda x: x[1])}                
            #
            #
            #xx5 = {k: {tup: xx3[tup] for tup in g}
            #       for k, g in xx2.items()}
            #
            step[asset].update({component: xx3[component]})
            #
            #subgroup = item[1].group_by(['assembly'])
            #step[project].update({asset:{}})
            #for item2 in subgroup:
            #    assembly = item2[0][0]
            #    #print(item2[0][0])
            #    yy = item2[1].to_dict(as_series=False)
            #    #xx1 = zip(yy['level'],
            #    #          yy['group_predecessor'],
            #    #          yy['group'])
            #    
        tree_root = dict_to_tree(step, node_name)
        #printTree(tree_root)
        return TreeGroup(tree_root)
    #
    def item(self, df, node_name: str):
        """ """
        new = df.select(['asset', 'component',
                         'assembly', 'item'])
        assets = new.group_by(['asset', 'component'])
        #
        #1 / 0
        step = defaultdict(dict)
        for item in assets:
            asset = item[0][0]
            component = item[0][1]
            yy = item[1].to_dict(as_series=False)
            xx1 = zip(yy['asset'],
                      yy['component'],
                      yy['assembly'],
                      yy['item'])
            #
            xx2 = {k: set([tup[1] for tup in g])
                   for k,g in groupby(xx1, lambda x: x[0])}                
            #
            xx1 = zip(yy['asset'],
                      yy['component'],
                      yy['assembly'],
                      yy['item'])            
            xx3 = {k: set([tup[2] for tup in g])
                   for k,g in groupby(xx1, lambda x: x[1])}                
            #
            xx1 = zip(yy['asset'],
                      yy['component'],
                      yy['assembly'],
                      yy['item'])                
            xx4 = {k: [tup[3] for tup in g]
                   for k,g in groupby(xx1, lambda x: x[2])}              
            #
            xx5 = {k: {tup: xx3[tup] for tup in g}
                   for k, g in xx2.items()}
            #
            #xx6 = {}
            for key, item in xx5.items():
                for key2, item2 in item.items():
                    step[key].update({key2: {}})
                    for item3 in item2:
                        step[key][key2].update({item3: xx4[item3]})
            #
            #1 / 0
            #step[asset].update({component: xx4[component]})
            #
            #subgroup = item[1].group_by(['assembly'])
            #step[project].update({asset:{}})
            #for item2 in subgroup:
            #    assembly = item2[0][0]
            #    #print(item2[0][0])
            #    yy = item2[1].to_dict(as_series=False)
            #    #xx1 = zip(yy['level'],
            #    #          yy['group_predecessor'],
            #    #          yy['group'])
            #    
        tree_root = dict_to_tree(step, node_name)
        #printTree(tree_root)
        return TreeGroup(tree_root)    
#
#
@dataclass
class TreeGroup:
    __slots__ = ['data']
    def __init__(self, data):
        self.data = data
        #self.children = []
    #
    #
    def __str__(self) -> str:
        """ """
        return printTree(self.data)
#
#
@dataclass
class TreeNode:
    __slots__ = ['name', 'children', 'data']
    def __init__(self, name):
        self.name = name
        self.children = []

def dict_to_tree(d, node_name):
    node = TreeNode(node_name)
    for k, v in d.items():
        if isinstance(v, dict):
            node.children.append(dict_to_tree(v, k))
        elif isinstance(v, list|tuple):
            child_node = TreeNode(k)
            child_node.children = [TreeNode(item) for item in v]
            node.children.append(child_node)
        else:
            child_node = TreeNode(k)
            child_node.data = v
            node.children.append(child_node)
    return node
#
#
class NodeT:
    def __init__(self, key):
        self.name = key
        self.children = {}
#
#
def build_tree(dct):
    root_key = next(iter(dct))
    root = NodeT(root_key)
    stack = [(iter(dct[root_key].items()), root)]
    while stack:
        children, parent_node = stack[-1]
        try:
            key, child = next(children)
            node = NodeT(key)
            parent_node.children[key] = node
            if isinstance(child, dict):
                stack.append((iter(child.items()), node))
        except StopIteration:
            stack.pop()
    return root
#
#
def print_tree_level(data:dict|list,
                     level:int=0):
    """ """
    if isinstance(data, dict):
        for key, value in data.items():
            print(
                "    " * (level - 1),
                "|-" if level else "",
                key,
                sep="",
            )
            print_tree_level(value, level + 1)
    elif isinstance(data, list):
        for item in data:
            print(
                "    " * (level - 1),
                "|-" if level else "",
                item,
                sep="",
            )
#
#
def recursive_items(dictionary):
    for key, value in dictionary.items():
        if type(value) is dict:
            yield (key, value)
            yield from recursive_items(value)
        else:
            yield (key, value)
#
def get_inner_dict(d):
    """ """
    for key, v in d.items():
        if isinstance(v, dict):
            return get_inner_dict(v) 
        else:
            return d
#
def recursive_search(data: dict|list, #target_key,
                     result: list|None = None):
    """ """
    # Node
    if result is None:
        result = []

    if isinstance(data, dict):
        for key, value in data.items():
            if not value:
                result.append(Node(x=key))
            else:
                if isinstance(value, list):
                    result.extend(value)
                else:
                    #recursive_search(value, result)
                    result.append(Node(x=key))
                    recursive_search(value, result[-1].children)
    elif isinstance(data, list):
        pass
        #for item in data:
        #    recursive_search(item, result)
        #result.extend(data)
    return result
#
#
@dataclass
class Node:
    __slots__ = ['name', 'children']
    def __init__(self, x, children=[]):
        self.name = x
        self.children = children
#
#
def printTree(root, markerStr="+- ", levelMarkers=[]):
    """
    Recursive function that prints the hierarchical structure of a tree including markers that indicate
    parent-child relationships between nodes.

    Parameters:
    - root: Node instance, possibly containing children Nodes
    - markerStr: String to print in front of each node  ("+- " by default)
    - levelMarkers: Internally used by recursion to indicate where to
                    print markers and connections (see explanations below)
    
    Example output:

    1
    +- 1.1
    |  +- 1.1.1
    |  |  +- 1.1.1.1
    |  |  +- 1.1.1.2
    |  +- 1.1.2
    |  |  +- 1.1.2.1
    |  |  +- 1.1.2.2
    |  |  +- 1.1.2.3
    |  |     +- 1.1.2.3.1
    |  +- 1.1.3
    +- 1.2
    |  +- 1.2.1
    |  +- 1.2.2
    +- 1.3
    +- 1.4
       +- 1.4.1
       +- 1.4.2
    """
    #
    logs = ""
    # Printed in front of nodes when there should be no connection or marker
    # See for example nodes 1.1.2.3.1, 1.4.1 and 1.4.2 above
    emptyStr = " "*len(markerStr)
    
    # Printed in front of nodes that are connected by a parent that is 
    # not the direct parent.
    # See for example nodes 1.2.1 and 1.2.2. The "|  " in front of them 
    # indicates that their parent 1.2 has a sibling (1.3) and they are 
    # connected. This string is NOT drawn for the last child of a node.
    # For example, node 1.4 is the last child of node 1 and it has two 
    # children (1.4.1 and 1.4.2). Drawing the connection string in front 
    # of 1.4.1 and 1.4.2 would be wrong as it would indicate that there 
    # is another child of node 1 coming after 1.4.2.
    connectionStr = "|" + emptyStr[:-1]

    level = len(levelMarkers)   # recursion level
    # levelMarkers indicates for each level if the empty string or the 
    # connection string should be printed. The last element of levelMarkers 
    # is ignored in this recursion step because we know that a new 
    # node has to be drawn (root). The last levelMarker will be used in
    # deeper recursions.
    mapper = lambda draw: connectionStr if draw else emptyStr
    markers = "".join(map(mapper, levelMarkers[:-1]))
    markers += markerStr if level > 0 else ""
    #print(f"{markers}{root.name}")
    logs += f"{markers}{root.name} \n"
    # After root has been printed, recurse down (depth-first) the child nodes.
    for i, child in enumerate(root.children):
        # The last child will not need connection markers on the current level 
        # (see example above)
        isLast = i == len(root.children) - 1
        logs += printTree(child, markerStr, [*levelMarkers, not isLast])
    #
    return logs
#
#
#