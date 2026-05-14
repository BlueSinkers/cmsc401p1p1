from node import Node
from domain import Domain
from tin import TIN
from point import Point

import math
import numpy as np
import matplotlib.pyplot as plt

class Tree(object):
    '''Creates Class tree'''
    def __init__(self,c):
        self.__root = Node()
        self.__capacity = c

    def get_root(self):
        return self.__root

    def get_leaf_threshold(self):
        return self.__capacity

    def build_tree(self,tin):
        # first we insert the vertices of the TIN
        for i in range(tin.get_vertices_num()):
            print ("INSERT POINT %s"%tin.get_vertex(i))
            self.insert_vertex(self.__root,0,tin.get_domain(),i,tin)
        for idx in range(tin.get_triangles_num()):
            tri = tin.get_triangle(idx)
            vis = set()
            for j in range(3):
                vi = tri.get_vertex(j)
                vx = tin.get_vertex(vi)
                nd = self.point_query(self.__root, 0, tin.get_domain(), vx, tin)
                if nd is not None:
                    if id(nd) not in vis:
                        nd.add_triangle(idx)
                        vis.add(id(nd))

    def preorder(self, node, node_label):
        if node is None:
            return

        if node.is_leaf():
            if node.get_vertices_num() == 0:
                print("     %d EMPTY LEAF" % node_label)
            else:
                vertices = node.get_vertices()
                vl = ""
                for i in range(len(vertices)):
                    vl = vl + str(vertices[i])
                    if i < len(vertices) - 1:
                        vl = vl + " "

                triangles = node.get_triangles()
                tl = ""
                for i in range(len(triangles)):
                    tl = tl + str(triangles[i])
                    if i < len(triangles) - 1:
                        tl = tl + " "

                print("     %d FULL LEAF" % node_label)
                print("          V %d [ %s ]" % (node.get_vertices_num(), vl))
                print("          T %d [ %s ]" % (node.get_triangles_num(), tl))
        else:
            print("     %d INTERNAL" % node_label)
            for i in range(4):
                cl = 4 * node_label + i + 1
                self.preorder(node.get_child(i), cl)

    def insert_vertex(self,node,node_label,node_domain,v_index,tin):
        if node_domain.contains_point(tin.get_vertex(v_index),tin.get_domain().get_max_point()):
            if node.is_leaf():
                if node.is_duplicate(v_index,tin): # if the inserting vertex is the same as one vertex in the tree.
                    return                          # do not insert it
                node.add_vertex(v_index) #update append list
                if node.overflow(self.__capacity):
                    # WE HAVE TO PERFORM A SPLIT OPERATION WHEN THE NUMBER OF VERTICES EXCEED CAPACITY
                    # current node become internal, and we initialize its children
                    node.init_children()
                    for i in node.get_vertices():
                        self.insert_vertex(node,node_label,node_domain,i,tin)
                    node.reset_vertices() # empty the list of the current node

            else: # otherwise we are visiting an INTERNAL node
                mid_point = node_domain.get_centroid()
                for i in range(4):
                    s_label,s_domain = node.compute_child_label_and_domain(i,node_label,node_domain,mid_point)
                    self.insert_vertex(node.get_child(i),s_label,s_domain,v_index,tin)

    def point_query(self, node, node_label, node_domain, search_point, tin):
        # node: Node object; node_label: int; node_domain: Domain object;search_point: Vertex object, the vertex you want to search
        # when point_query used in other functions for searching point:
        # node is the root of the tree,node_label is the node label of the root node(0), node_domain is the domain of the TIN(tin.get_domain()).
        # You will use this for identifying nodes containing the extreme vertices of a triangle
        #
        # This function will return the node that contains the input search_point.
        if node_domain.contains_point(search_point, tin.get_domain().get_max_point()):
            if node.is_leaf():
                isfound = False
                x = None  # x is the point id
                for i in node.get_vertices():  # for each point index in each node, if that point is equal to the query point, then it is found. Otherwise, it is not found.
                    if tin.get_vertex(i) == search_point: # here tin.get_vertex(i) and search_point are Vertex objects
                        isfound = True
                        x = i  # x is the point index that is equal to the search point.
                        print("Vertex "+str(x)+" is in Node "+str(node_label))
                        break
                if isfound:
                    return node
                else:
                    return None
            else:  # Internal node
                ### we visit the children in the following order: NW -> NE -> SW -> SE
                mid_point = node_domain.get_centroid()
                s_label, s_domain = node.compute_child_label_and_domain(0, node_label, node_domain, mid_point)
                ret_node = self.point_query(node.get_child(0), s_label, s_domain, search_point, tin)
                if ret_node is not None:
                    return ret_node
                else:
                    s_label, s_domain = node.compute_child_label_and_domain(1, node_label, node_domain, mid_point)
                    ret_node = self.point_query(node.get_child(1), s_label, s_domain, search_point, tin)
                    if ret_node is not None:
                        return ret_node
                    else:
                        s_label, s_domain = node.compute_child_label_and_domain(2, node_label, node_domain, mid_point)
                        ret_node = self.point_query(node.get_child(2), s_label, s_domain, search_point, tin)
                        if ret_node is not None:
                            return ret_node
                        else:
                            s_label, s_domain = node.compute_child_label_and_domain(3, node_label, node_domain, mid_point)
                            ret_node = self.point_query(node.get_child(3), s_label, s_domain, search_point, tin)
                            return ret_node


    def get_points(self, tin, pts):
        """return xs,ys"""
        xs = list()
        ys = list()
        for v in pts:
            xs.append(tin.get_vertex(v).get_x())
            ys.append(tin.get_vertex(v).get_y())
        return xs,ys

    def get_pts_feature_values(self,tin, fid):
        vals=list()
        for v in range(tin.get_vertices_num()):
            ver = tin.get_vertex(v)
            #print(ver, fid,ver.get_fields_num() )
            #ver.print_fields()
            if fid >= ver.get_fields_num():
                import sys
                sys.exit()
            else:
                vals.append(ver.get_field(fid))
        return vals

    def roughness(self, node, tin):
        """
        Compute the roughness of each vertex in the TIN based on the vertex-vertex relationships in each leaf node of the PR quadtree.
        The roughness of each vertex needs to be stored as a field value in the vertex via `add_field` function.
        """
        if node.is_leaf():
            if node.get_vertices_num() == 0:
                return
            vvs = node.extract_vvs(tin)
            p = 0
            while p < len(node.get_vertices()):
                gv = node.get_vertices()[p]
                nb = list(vvs[p])
                s = list(nb)
                s.append(gv)
                k = len(s)
                if k < 2:
                    tin.get_vertex(gv).add_field(0.0)
                    p = p + 1
                    continue
                fa = 0.0
                i = 0
                while i < k:
                    fa = fa + tin.get_vertex(s[i]).get_z()
                    i = i + 1
                fa = fa / k
                vs = 0.0
                j = 0
                while j < k:
                    z = tin.get_vertex(s[j]).get_z()
                    vs = vs + (z - fa) * (z - fa)
                    j = j + 1
                r = math.sqrt(vs / (k - 1))
                tin.get_vertex(gv).add_field(r)
                p = p + 1
        else:
            i = 0
            while i < 4:
                self.roughness(node.get_child(i), tin)
                i = i + 1

    def curvature(self, node, tin):
        if node.is_leaf():
            if node.get_vertices_num() == 0:
                return
            vts = node.extract_vts(tin)
            p = 0
            while p < len(node.get_vertices()):
                gv = node.get_vertices()[p]
                tl = vts[p]
                if len(tl) == 0:
                    tin.get_vertex(gv).add_field(0.0)
                    p = p + 1
                    continue
                gv_vertex = tin.get_vertex(gv)
                th = 0.0
                nc = {}
                i = 0
                while i < len(tl):
                    ti = tl[i]
                    t = tin.get_triangle(ti)
                    c = [t.get_vertex(0), t.get_vertex(1), t.get_vertex(2)]
                    a = -1
                    b = -1
                    j = 0
                    while j < 3:
                        if c[j] != gv:
                            if a == -1:
                                a = c[j]
                            else:
                                b = c[j]
                        j = j + 1
                    va = tin.get_vertex(a)
                    vb = tin.get_vertex(b)
                    th = th + self.angle(va, gv_vertex, vb)
                    nc[a] = nc.get(a, 0) + 1
                    nc[b] = nc.get(b, 0) + 1
                    i = i + 1
                bnd = False
                for cnt in nc.values():
                    if cnt != 2:
                        bnd = True
                if not bnd:
                    kc = 2 * math.pi - th
                else:
                    kc = math.pi - th
                tin.get_vertex(gv).add_field(kc)
                p = p + 1
        else:
            i = 0
            while i < 4:
                self.curvature(node.get_child(i), tin)
                i = i + 1
    
    def angle(self, v1, v2, v3):
        """
        Compute the angle between (v1, v2) and (v2, v3) in radians.
        """
        V21 = [
            v1.get_c(0) - v2.get_c(0),
            v1.get_c(1) - v2.get_c(1),
            v1.get_z() - v2.get_z(),
        ]
        V23 = [
            v3.get_c(0) - v2.get_c(0),
            v3.get_c(1) - v2.get_c(1),
            v3.get_z() - v2.get_z(),
        ]
        cos_angle = np.dot(V21, V23) / (
            np.sqrt(np.dot(V21, V21)) * np.sqrt(np.dot(V23, V23))
        )
        cos_angle = float(np.clip(cos_angle, -1.0, 1.0))
        angle = np.arccos(cos_angle)
        return angle
    
    def identify_maxima(self, node, mx, tin):
        if node.is_leaf():
            if node.get_vertices_num() == 0:
                return
            vvs = node.extract_vvs(tin)
            p = 0
            while p < len(node.get_vertices()):
                gv = node.get_vertices()[p]
                nb = vvs[p]
                if len(nb) == 0:
                    p = p + 1
                    continue
                zv = tin.get_vertex(gv).get_z()
                is_max = True
                for u in nb:
                    if tin.get_vertex(u).get_z() >= zv:
                        is_max = False
                        break
                if is_max:
                    mx.append(gv)
                p = p + 1
        else:
            i = 0
            while i < 4:
                self.identify_maxima(node.get_child(i), mx, tin)
                i = i + 1