import argparse
from os import makedirs
from os.path import exists
from pathlib import Path

from cache import Cache
from dataset import Dataset, read_dataset_from_file, DatasetEntry
from fetch import Fetcher
from materialize import Materializer


def action_cache(dataset: Dataset, cache_dir: str, ns: argparse.Namespace):
    fetcher = Fetcher()
    cache = Cache({})

    if not exists(cache_dir):
        makedirs(cache_dir)

    cache_path = Path(cache_dir)
    state_path = cache_path.joinpath('cache.tsv')

    if exists(state_path):
        cache.load_state(state_path)

    for entry in dataset.entries:
        if cache.has_key(entry.url):
            continue
        print(f'Fetching {entry.url}...')
        file_name = fetcher.fetch(entry.url, cache_path)
        cache.put(entry.url, file_name)
        cache.save_state(state_path)

def action_materialize(dataset: Dataset, cache_dir: str, ns: argparse.Namespace):
    cache_path = Path(cache_dir)
    state_path = cache_path.joinpath('cache.tsv')
    cache = Cache({})
    materializer = Materializer()

    if not exists(state_path):
        raise Exception(f'No cache present at {state_path}')

    cache.load_state(state_path)

    for entry in dataset.entries:
        source_path = Path(cache_dir, cache.get(entry.url))
        materializer.materialize(source_path, Path('.'), entry)

def action_template():
    import inspect
    args = inspect.getfullargspec(DatasetEntry).args[1:]
    print(','.join(args))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('-d', '--dataset')
    parser.add_argument('-c', '--cache', default='cache')

    sp = parser.add_subparsers()

    cache_parser = sp.add_parser('cache')
    cache_parser.set_defaults(fn=action_cache)

    materialize_parser = sp.add_parser('materialize')
    materialize_parser.set_defaults(fn=action_materialize)

    template_parser = sp.add_parser('template')
    template_parser.set_defaults(fn=action_template)

    # Run

    ns = parser.parse_args()

    if not hasattr(ns, 'fn'):
        raise AssertionError('No action selected')

    if ns.fn == action_template:
        action_template()
        return

    cache_dir = ns.cache
    ds = read_dataset_from_file(ns.dataset)

    ns.fn(ds, cache_dir, ns)

if __name__ == '__main__':
    main()