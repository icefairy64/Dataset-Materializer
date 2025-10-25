from os import PathLike


class Cache:
    def __init__(self, state: dict[str, str]):
        self.state = state

    def load_state(self, file: str | PathLike[str]):
        for line in open(file, 'r').readlines():
            [key, val] = line.split('\t')
            self.state[key] = val

    def save_state(self, file: str | PathLike[str]):
        with open(file, 'w') as f:
            for key in self.state:
                f.writelines([f'{key}\t{self.state[key]}'])

    def has_key(self, key: str):
        return key in self.state

    def put(self, key: str, value: str):
        self.state[key] = value

    def get(self, key: str):
        return self.state[key]