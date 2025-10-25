import csv
from typing import Iterable, Literal


class DatasetEntry:
    def __init__(self, url: str, target_dir: str, kind: Literal['video', 'image'], start_time: str | None, duration: str | None, prompt: str):
        self.url = url
        self.kind = kind
        self.target_dir = target_dir
        self.start_time = start_time
        self.duration = duration
        self.prompt = prompt


class Dataset:
    def __init__(self, src: Iterable[str]):
        self.entries: list[DatasetEntry] = []

        reader = csv.reader(src)
        header = next(reader)
        for line in reader:
            args = {}
            for idx, cell in enumerate(line):
                if cell == '':
                    cell = None
                args[header[idx]] = cell
            self.entries.append(DatasetEntry(**args))


def read_dataset_from_file(file: str):
    lines = open(file, 'r').readlines()
    return Dataset(lines)