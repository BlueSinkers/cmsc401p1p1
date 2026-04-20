from domain import Domain
from triangle import Triangle
from point import Point


class Node(object):
    def __init__(self):
        self.__vertex_ids = []
        self.__triangle_ids = []
        self.__children = None

    def add_vertex(self, vertex_id):
        self.__vertex_ids.append(vertex_id)

    def add_triangle(self, tri_id):
        self.__triangle_ids.append(tri_id)

    def init_children(self):
        self.__children = [Node() for _ in range(4)]

    def get_child(self, i):
        return self.__children[i]

    def reset_vertices(self):
        self.__vertex_ids = []

    def overflow(self, capacity):
        return len(self.__vertex_ids) >= max(2, capacity - 1)

    def compute_child_label_and_domain(self, child_pos, node_label, node_domain, mid_point):
        if child_pos == 0:
            min_pt = Point(node_domain.get_min_point().get_x(), mid_point.get_y())
            max_pt = Point(mid_point.get_x(), node_domain.get_max_point().get_y())
            return 4 * node_label + 1, Domain(min_pt, max_pt)
        elif child_pos == 1:
            return 4 * node_label + 2, Domain(mid_point, node_domain.get_max_point())
        elif child_pos == 2:
            return 4 * node_label + 3, Domain(node_domain.get_min_point(), mid_point)
        elif child_pos == 3:
            min_pt = Point(mid_point.get_x(), node_domain.get_min_point().get_y())
            max_pt = Point(node_domain.get_max_point().get_x(), mid_point.get_y())
            return 4 * node_label + 4, Domain(min_pt, max_pt)
        return None, None

    def is_duplicate(self, v_idx, tin):
        for i in self.__vertex_ids:
            if tin.get_vertex(i) == tin.get_vertex(v_idx):
                return True
        return False

    def get_vertices(self):
        return self.__vertex_ids

    def get_vertices_num(self):
        return len(self.__vertex_ids)

    def get_triangles(self):
        return self.__triangle_ids

    def get_triangles_num(self):
        return len(self.__triangle_ids)

    def is_leaf(self):
        return self.__children is None
