# Terrain & Canopy Modeling (PR-Quadtree)

Run from the project root:
  Task 1 (bathymetric): python main.py data/test_bathymetric.pts 5
  Task 2 (canopy):      python main2.py data/test_chm.pts 5

Arguments: <point_file> <capacity>, where capacity is the quadtree leaf capacity (try 5, 10, or 15). This represents the number of points allowed until the tree splits at that point.