import subprocess
from os.path import splitext
from urllib.parse import urlparse
from os import PathLike
from pathlib import PurePath


class Fetcher:
    def fetch(self, uri: str, target_dir: str | PathLike[str]) -> str:
        parts = urlparse(uri)
        if parts.scheme.startswith('http'):
            return self._fetch_ytdlp(uri, target_dir)
        raise NotImplementedError(f'"{parts.scheme}" scheme is not supported')

    def _fetch_ytdlp(self, uri: str, target_dir: str | PathLike[str]) -> str:
        target_file_template = PurePath(target_dir, '%(id)s.%(ext)s')
        custom_filename = None

        if 'id=' in uri:
            parts = urlparse(uri)
            id_part = next(x for x in parts.query.split('&') if x.startswith('id='))
            id = id_part.split('=')[1]
            custom_filename = f'{parts.hostname}_{id}'
            target_file_template = PurePath(target_dir, f'{custom_filename}.%(ext)s')

        result = subprocess.run(['yt-dlp', '-o', str(target_file_template), '--no-simulate', '--print', '%(id)s.%(ext)s', uri], stdout=subprocess.PIPE)
        result.check_returncode()
        out = result.stdout.decode('utf-8')
        result_filename = out.splitlines()[0]

        if custom_filename is None:
            return result_filename

        result_file_ext = splitext(result_filename)[1]
        return f'{custom_filename}{result_file_ext}'