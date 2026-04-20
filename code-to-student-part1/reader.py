import sys
import getopt

from tin import TIN
from vertex import Vertex
from triangle import Triangle
from domain import Domain

class Reader(object):
    def read_tin_file(self, filepath):
        with open(filepath) as infile:
            tin = TIN()
            _ = infile.readline()
            line = infile.readline().split()
            num_vertices = int(line[0])
            num_triangles = int(line[1])

            for i in range(num_vertices):
                parts = infile.readline().split()
                v = Vertex(float(parts[0]), float(parts[1]), float(parts[2]))
                tin.add_vertex(v)
                if i == 0:
                    tin.set_domain(v, v)
                else:
                    tin.get_domain().resize(v)

            print("START INPUT TRIANGLES")
            for i in range(num_triangles):
                parts = infile.readline().split()
                t = Triangle(int(parts[1]), int(parts[2]), int(parts[3]))
                tin.add_triangle(t)
            print(tin.get_triangles_num())
            print("END INPUT TRIANGLES")

        return tin
