#!/usr/bin/python3
import sys
import os

from reader import Reader
from tin import TIN
from tree import Tree
from point import Point

from scipy.spatial import Delaunay

import numpy as np
from matplotlib import cm
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
from matplotlib.collections import PolyCollection
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.ticker import LinearLocator, FormatStrFormatter


def generate_TIN(pts_file):
    points = np.empty(shape=[0, 2])
    with open(pts_file) as infile:
        num_points = int(infile.readline().strip())
        zs = []
        for _ in range(num_points):
            line = infile.readline().split()
            x, y, z = float(line[0]), float(line[1]), float(line[2])
            zs.append(z)
            points = np.append(points, [[x, y]], axis=0)

    triangles = Delaunay(points)

    tris = np.empty(shape=[0, 3])
    used_pts = set()
    for tri in triangles.simplices:
        used_pts.update(tri)

    old_to_new = {}
    zs_out = []
    points_out = np.empty(shape=[0, 2])
    for pid in used_pts:
        points_out = np.append(points_out, [[points[pid][0], points[pid][1]]], axis=0)
        old_to_new[pid] = len(points_out) - 1
        zs_out.append(zs[pid])

    for tri in triangles.simplices:
        nv1 = old_to_new[tri[0]]
        nv2 = old_to_new[tri[1]]
        nv3 = old_to_new[tri[2]]
        tris = np.append(tris, [[nv1, nv2, nv3]], axis=0)

    tin_file = "pts-dt.off"
    with open(tin_file, "w") as out:
        out.write("OFF\n")
        out.write("{} {} 0\n".format(len(points_out), len(tris)))
        for pid in range(len(points_out)):
            out.write("{} {} {}\n".format(points_out[pid][0], points_out[pid][1], zs_out[pid]))
        for tri in tris:
            out.write("3 {} {} {}\n".format(int(tri[0]), int(tri[1]), int(tri[2])))

    return tin_file, points_out, zs_out, tris


def plot_tin_with_marks(xs, ys, zs, tris, vals, mxs, mys, mzs, filename="test"):
    tri_avg = []
    for tri in tris:
        avg = (vals[int(tri[0])] + vals[int(tri[1])] + vals[int(tri[2])]) / 3
        tri_avg.append(avg)

    zs_np = np.array(zs)
    triang = mtri.Triangulation(xs, ys, tris)
    masked = triang.get_masked_triangles()
    verts = np.stack((triang.x[masked], triang.y[masked], zs_np[masked]), axis=-1)

    norm = cm.colors.Normalize(vmin=min(tri_avg), vmax=max(tri_avg))
    my_col = cm.jet(norm(tri_avg))

    collection = Poly3DCollection(verts)
    collection.set_facecolor(my_col)

    fig = plt.figure(figsize=plt.figaspect(0.5))
    ax = fig.add_subplot(projection="3d")
    ax.add_collection(collection)
    ax.scatter(mxs, mys, mzs, c="r", marker="^", s=40)

    ax.set_title(filename)
    ax.set_xlim3d(min(xs), max(xs))
    ax.set_xlabel("X")
    ax.set_ylim3d(min(ys), max(ys))
    ax.set_ylabel("Y")
    ax.set_zlim3d(min(zs), max(zs))
    ax.set_zlabel("Z")
    ax.autoscale_view()

    m = cm.ScalarMappable(cmap=cm.jet, norm=norm)
    m.set_array([])
    fig.colorbar(m, ax=ax, location="left")

    plt.savefig(filename + ".png", dpi=96)
    plt.show()


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python main.py [point file] [capacity]")
        sys.exit()

    point_file = sys.argv[1]
    capacity = int(sys.argv[2])

    tin_file, pts, zs, tris = generate_TIN(point_file)
    plot_tin_with_marks(pts[:, 0], pts[:, 1], zs, tris, zs, [], [], [], "tin-og")

    reader = Reader()
    tin = reader.read_tin_file(tin_file)

    tree = Tree(capacity)
    tree.build_tree(tin)
    print("START TRIANGLE PR")
    tree.preorder(tree.get_root(), 0, tin.get_domain(), tin)
    print("END TRIANGLE PR")
