from node import Node
from domain import Domain
from tin import TIN
from point import Point

import math
import numpy as np
import matplotlib.pyplot as plt


class Tree(object):
    def __init__(self, capacity):
        self.__root = Node()
        self.__capacity = capacity

    def get_root(self):
        return self.__root

    def get_leaf_threshold(self):
        return self.__capacity

    def build_tree(self, tin):
        for i in range(tin.get_vertices_num()):
            print("INSERT POINT %s" % tin.get_vertex(i))
            self.insert_vertex(self.__root, 0, tin.get_domain(), i, tin)

        for tri_idx in range(tin.get_triangles_num()):
            tri = tin.get_triangle(tri_idx)
            v0 = tri.get_vertex(0)
            v1 = tri.get_vertex(1)
            v2 = tri.get_vertex(2)
            print("INSERT TRIANGLE %d - %d %d %d" % (tri_idx, v0, v1, v2))
            visited = set()
            for pos in range(3):
                v_idx = tri.get_vertex(pos)
                vertex = tin.get_vertex(v_idx)
                node = self.point_query(self.__root, 0, tin.get_domain(), vertex, tin)
                if node is not None and id(node) not in visited:
                    node.add_triangle(tri_idx)
                    visited.add(id(node))

    def preorder(self, node, label, domain, tin):
        if node is None:
            return
        if node.is_leaf():
            if node.get_vertices_num() == 0:
                print("     %d EMPTY LEAF" % label)
            else:
                v_list = " ".join(str(v) for v in node.get_vertices())
                t_list = " ".join(str(t) for t in node.get_triangles())
                print("     %d FULL LEAF" % label)
                print("          V %d [ %s ]" % (node.get_vertices_num(), v_list))
                print("          T %d [ %s ]" % (node.get_triangles_num(), t_list))
        else:
            print("     %d INTERNAL" % label)
            mid = domain.get_centroid()
            for i in range(4):
                child_label, child_domain = node.compute_child_label_and_domain(i, label, domain, mid)
                self.preorder(node.get_child(i), child_label, child_domain, tin)

    def insert_vertex(self, node, label, domain, v_idx, tin):
        if not domain.contains_point(tin.get_vertex(v_idx), tin.get_domain().get_max_point()):
            return
        if node.is_leaf():
            if node.is_duplicate(v_idx, tin):
                return
            node.add_vertex(v_idx)
            if node.overflow(self.__capacity):
                node.init_children()
                for i in node.get_vertices():
                    self.insert_vertex(node, label, domain, i, tin)
                node.reset_vertices()
        else:
            mid = domain.get_centroid()
            for i in range(4):
                child_label, child_domain = node.compute_child_label_and_domain(i, label, domain, mid)
                self.insert_vertex(node.get_child(i), child_label, child_domain, v_idx, tin)

    def point_query(self, node, label, domain, search_point, tin):
        if not domain.contains_point(search_point, tin.get_domain().get_max_point()):
            return None
        if node.is_leaf():
            for i in node.get_vertices():
                if tin.get_vertex(i) == search_point:
                    print("Vertex " + str(i) + " is in Node " + str(label))
                    return node
            return None
        mid = domain.get_centroid()
        for i in range(4):
            child_label, child_domain = node.compute_child_label_and_domain(i, label, domain, mid)
            result = self.point_query(node.get_child(i), child_label, child_domain, search_point, tin)
            if result is not None:
                return result
        return None

    def get_points(self, tin, pts):
        xs = []
        ys = []
        for v in pts:
            xs.append(tin.get_vertex(v).get_x())
            ys.append(tin.get_vertex(v).get_y())
        return xs, ys

    def get_pts_feature_values(self, tin, fid):
        vals = []
        for v in range(tin.get_vertices_num()):
            ver = tin.get_vertex(v)
            if fid >= ver.get_fields_num():
                import sys
                sys.exit()
            else:
                vals.append(ver.get_field(fid))
        return vals
