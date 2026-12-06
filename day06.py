from pathlib import Path

import networkx

TEST_INPUT = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""


def parse_input(puzzle: str) -> networkx.Graph:
    graph = networkx.Graph()
    for line in puzzle.splitlines():
        source, connections = line.split("-")
        for dest in connections.split(","):
            graph.add_edge(int(source), int(dest))

    return graph


def part_one(puzzle: str) -> int:
    """Find the node in the middle of the graph"""
    graph = parse_input(puzzle)
    corners = []
    for node in graph.nodes:
        if len(list(graph.neighbors(node))) == 2:
            corners.append(node)
    assert len(corners) == 4, corners
    edge_lengths = sorted(
        (
            (corner, networkx.shortest_path(graph, corners[0], corner))
            for corner in corners[1:]
        ),
        key=lambda k: (len(k[1]), k[0]),
    )
    # the first two are our shorter edges
    short_edge = edge_lengths[0][1]
    midpoint_1 = short_edge[len(short_edge) // 2]
    # now get the path from the opposite side
    far_corner = edge_lengths[2][0]
    another_corner = edge_lengths[1][0]
    far_edge = networkx.shortest_path(graph, far_corner, another_corner)
    assert len(far_edge) == len(short_edge)
    midpoint_2 = far_edge[len(far_edge) // 2]
    # now the midpoint of that path is our answer
    up_the_gut = networkx.shortest_path(graph, midpoint_1, midpoint_2)
    return up_the_gut[len(up_the_gut) // 2]


def locate_node(
    graph: networkx.Graph, top_edge: list[int], left_edge: list[int], node: int
) -> tuple[int, int]:
    if node in top_edge:
        y = 0
        x = top_edge.index(node)
    elif node in left_edge:
        x = 0
        y = left_edge.index(node)
    else:
        x = y = len(top_edge) + 1
        for edge_node in top_edge:
            dist = networkx.shortest_path_length(graph, edge_node, node)
            if dist < y:
                y = dist
        for edge_node in left_edge:
            dist = networkx.shortest_path_length(graph, edge_node, node)
            if dist < x:
                x = dist

    return x, y


def part_two(puzzle: str) -> tuple[int, int]:
    """After rotating/flipping, what are the coordinates of light 2026?"""
    if puzzle == TEST_INPUT:
        light_1_dest = 11, 20
        light_2_dest = 10, 22
        light_3_dest = 12, 20
        target = 7
    else:
        light_1_dest = 47, 30
        light_2_dest = 29, 59
        light_3_dest = 56, 35
        target = 2026
    graph = parse_input(puzzle)
    corners = []
    for node in graph.nodes:
        if len(list(graph.neighbors(node))) == 2:
            corners.append(node)
    assert len(corners) == 4, corners
    edge_lengths = sorted(
        (
            (corner, networkx.shortest_path(graph, corners[0], corner))
            for corner in corners[1:]
        ),
        key=lambda k: (len(k[1]), k[0]),
    )
    # the first two are our shorter edges
    top_left = corners[0]
    top_right = edge_lengths[0][0]
    bottom_left = edge_lengths[1][0]
    bottom_right = edge_lengths[2][0]
    top_edge = networkx.shortest_path(graph, top_left, top_right)
    left_edge = networkx.shortest_path(graph, top_left, bottom_left)
    bottom_edge = networkx.shortest_path(graph, bottom_left, bottom_right)
    right_edge = networkx.shortest_path(graph, top_right, bottom_right)
    # test grid looks like this im the puzzle:
    # 4 9 2
    # 1 6 5
    # 3 8 7
    # but networkx renders it as
    # 7 5 2
    # 8 6 9
    # 3 1 4
    x1, y1 = locate_node(graph, top_edge, left_edge, 1)
    x2, y2 = locate_node(graph, top_edge, left_edge, 2)
    x3, y3 = locate_node(graph, top_edge, left_edge, 3)
    xtarget, ytarget = locate_node(graph, top_edge, left_edge, target)

    for top, left in [
        # 7 5 2
        # 8
        # 3
        (top_edge, left_edge),
        # flip x
        # 2 5 7
        # 9
        # 4
        (list(reversed(top_edge)), right_edge),
        # flip y
        # 3 1 4
        # 8
        # 7
        (bottom_edge, list(reversed(left_edge))),
        # flip both
        # 4 1 3
        # 9
        # 2
        (list(reversed(right_edge)), list(reversed(bottom_edge))),
        # rotate +90
        # 3 8 7
        # 1
        # 4
        (list(reversed(left_edge)), bottom_edge),
        # rotate -90
        # 2 9 4
        # 5
        # 7
        (right_edge, list(reversed(top_edge))),
        # rotate +90 & flip x
        # 7 8 3
        # 5
        # 2
        (left_edge, top_edge),
        # rotate +90 & flip y
        # 4 9 2
        # 1
        # 3
        (list(reversed(bottom_edge)), list(reversed(right_edge))),
    ]:
        assert top[0] == left[0]
        x1, y1 = locate_node(graph, top, left, 1)
        x2, y2 = locate_node(graph, top, left, 2)
        x3, y3 = locate_node(graph, top, left, 3)
        dx = light_1_dest[0] - x1
        dy = light_1_dest[1] - y1
        if (x2 + dx, y2 + dy) == light_2_dest and (x3 + dx, y3 + dy) == light_3_dest:
            xtarget, ytarget = locate_node(graph, top, left, target)
            return (xtarget + dx, ytarget + dy)
    raise ValueError("bad rotation?")


def main():
    assert (calculated := part_one(TEST_INPUT)) == 6, calculated
    puzzle = Path("day06.txt").read_text()
    print(part_one(puzzle))
    assert (calulated := part_two(TEST_INPUT)) == (12, 22), calulated
    x, y = part_two(puzzle)
    print(f"{x},{y}")


if __name__ == "__main__":
    main()
