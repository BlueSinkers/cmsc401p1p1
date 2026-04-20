## Project submission Part 1 CMSC401

Minimal use of AI simply for *understanding* the codebase and the task -- I did NOT use AI for the actual coding component.

To run the program:

``` python main.py [path to .pts file] [capacity]```

Example runs that you could do:
- ```python main.py data_part1/input_vertices_1.pts 3```
- ```python main.py data_part1/input_vertices_2.pts 3```
- ```python main.py data_part1/input_vertices_3.pts 3```

The program will do the following:

1. Generate a TIN from input file using Delaunay triangulation
2. Build PR-Quadtree w/ given capacity
3. Print triangle insertion process (based on specifications in the proj pdf)


