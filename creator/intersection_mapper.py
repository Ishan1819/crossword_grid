def generate_intersection_map(puzzle: dict) -> dict[str, list[str]]:
    grid = puzzle["grid"]
    words = puzzle["words"]
    result = {word["id"]: [] for word in words}
    for left in words:
        for right in words:
            if left["id"] == right["id"]:
                continue
            lr, lc = left["row"] - 1, left["col"] - 1
            rr, rc = right["row"] - 1, right["col"] - 1
            ldr, ldc = (0, 1) if left["direction"] == "across" else (1, 0)
            rdr, rdc = (0, 1) if right["direction"] == "across" else (1, 0)
            intersects = False
            for i in range(len(left["answer"])):
                for j in range(len(right["answer"])):
                    if (lr + ldr * i, lc + ldc * i) == (rr + rdr * j, rc + rdc * j):
                        intersects = True
            if intersects:
                result[left["id"]].append(right["id"])
    return result
