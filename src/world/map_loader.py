class MapLoader:
    @staticmethod
    def load(path):
        rows = []

        with open(path, "r") as file:
            for line in file:
                rows.append(list(map(int, line.strip().split())))

        return rows