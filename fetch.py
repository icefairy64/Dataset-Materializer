import subprocess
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
        result = subprocess.run(['yt-dlp', '-o', str(target_file_template), '--no-simulate', '--print', '%(id)s.%(ext)s', uri], stdout=subprocess.PIPE)
        result.check_returncode()
        out = result.stdout.decode('utf-8')
        return out.splitlines()[0]