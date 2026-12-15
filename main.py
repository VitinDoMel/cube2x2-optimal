import os
from itertools import product
from operator import itemgetter


def clockwise(vector, axis):
    # A clockwise turn is a negative quarter turn about the outward normal.
    rotated = list(vector)
    first, second = (axis + 1) % 3, (axis + 2) % 3
    rotated[first], rotated[second] = vector[second], -vector[first]
    return tuple(rotated)


def sticker_turns():
    stickers = [
        (corner, tuple(corner[axis] if i == axis else 0 for i in range(3)))
        for corner in product((-1, 1), repeat=3)
        for axis in range(3)
    ]
    positions = {sticker: i for i, sticker in enumerate(stickers)}
    moves = {}
    for symbol, axis in ((b"U", 1), (b"R", 0), (b"F", 2)):
        quarter = list(range(len(stickers)))
        for source, (corner, normal) in enumerate(stickers):
            if corner[axis] == 1:
                target = (clockwise(corner, axis), clockwise(normal, axis))
                quarter[positions[target]] = source

        half = [quarter[index] for index in quarter]
        reverse = [quarter[index] for index in half]
        moves[symbol] = itemgetter(*quarter)
        moves[symbol + b"2"] = itemgetter(*half)
        moves[symbol + b"'"] = itemgetter(*reverse)
    return moves, tuple(range(len(stickers)))


def turn_options(moves):
    # Two turns of one face combine into at most one turn.
    indexed = tuple((b"URF".index(symbol[0]), turn) for symbol, turn in moves.items())
    by_previous_face = [
        tuple((face, turn) for face, turn in indexed if face != previous)
        for previous in range(3)
    ]
    return (*by_previous_face, indexed)


def solved_distances(solved, options, radius):
    distances = {solved: 0}
    frontier = [(solved, 3)]
    for depth in range(1, radius + 1):
        new_frontier = []
        for state, previous_face in frontier:
            for face, turn in options[previous_face]:
                reached = turn(state)
                if reached not in distances:
                    distances[reached] = depth
                    new_frontier.append((reached, face))
        frontier = new_frontier
    return distances


def shortest_distance(start, options, distances, radius, bound):
    hit = distances.get(start)
    if hit is not None:
        return hit

    seen = {start}
    frontier = [(start, 3)]
    for depth in range(1, bound - radius):
        next_frontier = []
        for state, previous_face in frontier:
            for face, turn in options[previous_face]:
                reached = turn(state)
                if reached in distances:
                    # The first layer to enter the solved region meets its boundary.
                    return radius + depth
                if reached not in seen:
                    seen.add(reached)
                    next_frontier.append((reached, face))
        frontier = next_frontier
    # Reversing the input scramble supplies this upper bound.
    return bound


def solve_batch(scrambles):
    moves, solved = sticker_turns()
    options = turn_options(moves)
    radius = min(4, max(map(len, scrambles)))
    distances = solved_distances(solved, options, radius)
    cache = {}
    for scramble in scrambles:
        state = solved
        for symbol in scramble:
            state = moves[symbol](state)
        answer = cache.get(state)
        if answer is None:
            answer = shortest_distance(state, options, distances, radius, len(scramble))
            cache[state] = answer
        yield str(answer)


def main():
    source = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    target = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name, = os.listdir(source)
    with open(os.path.join(source, name), "rb") as stream:
        next(stream)
        scrambles = [line.split()[1:] for line in stream]

    with open(os.path.join(target, name[:-3] + ".out"), "wb") as stream:
        stream.write(("\n".join(solve_batch(scrambles)) + "\n").encode("ascii"))


if __name__ == "__main__":
    main()
