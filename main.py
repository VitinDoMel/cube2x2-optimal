from itertools import product
from operator import itemgetter
import os


def turns():
    """Build sticker permutations from corner coordinates and face normals."""
    stickers = []
    for corner in product((-1, 1), repeat=3):
        for axis in range(3):
            normal = tuple(corner[axis] if i == axis else 0 for i in range(3))
            stickers.append((corner, normal))
    index = {sticker: i for i, sticker in enumerate(stickers)}

    def rotate(vector, axis):
        result = list(vector)
        a, b = (axis + 1) % 3, (axis + 2) % 3
        result[a], result[b] = vector[b], -vector[a]
        return tuple(result)

    moves = {}
    for face, axis in ((b"U", 1), (b"R", 0), (b"F", 2)):
        quarter = list(range(24))
        for source, (corner, normal) in enumerate(stickers):
            if corner[axis] == 1:
                destination = (rotate(corner, axis), rotate(normal, axis))
                quarter[index[destination]] = source
        half = [quarter[i] for i in quarter]
        inverse = [quarter[i] for i in half]
        moves[face] = itemgetter(*quarter)
        moves[face + b"2"] = itemgetter(*half)
        moves[face + b"'"] = itemgetter(*inverse)
    return moves


def near_solved(solved, moves, radius):
    distances = {solved: 0}
    frontier = [solved]
    for depth in range(1, radius + 1):
        next_frontier = []
        for state in frontier:
            for turn in moves:
                neighbor = turn(state)
                if neighbor not in distances:
                    distances[neighbor] = depth
                    next_frontier.append(neighbor)
        frontier = next_frontier
    return distances


def distance(state, moves, distances, radius, upper):
    known = distances.get(state)
    if known is not None:
        return known

    visited = {state}
    frontier = [state]
    for depth in range(1, upper - radius):
        next_frontier = []
        for current in frontier:
            for turn in moves:
                neighbor = turn(current)
                # The first layer that enters the solved ball touches its boundary.
                if neighbor in distances:
                    return depth + radius
                if neighbor not in visited:
                    visited.add(neighbor)
                    next_frontier.append(neighbor)
        frontier = next_frontier
    return upper


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name, = os.listdir(input_dir)
    with open(os.path.join(input_dir, name), "rb") as stream:
        stream.readline()
        scrambles = [line.split()[1:] for line in stream]

    moves = turns()
    all_turns = tuple(moves.values())
    solved = tuple(range(24))
    radius = min(4, max(map(len, scrambles)))
    distances = near_solved(solved, all_turns, radius)
    answers = []
    cache = {}
    for scramble in scrambles:
        state = solved
        for move in scramble:
            state = moves[move](state)
        answer = cache.get(state)
        if answer is None:
            answer = distance(state, all_turns, distances, radius, len(scramble))
            cache[state] = answer
        answers.append(str(answer))

    with open(os.path.join(output_dir, name[:-3] + ".out"), "w", newline="\n") as stream:
        stream.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
