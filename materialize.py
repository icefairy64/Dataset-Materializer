import subprocess
from os.path import splitext
from pathlib import Path
from os import PathLike

from dataset import DatasetEntry


class Materializer:
    def materialize(self, source_path: PathLike[str], dest_path: PathLike[str], entry: DatasetEntry):
        target_file_path = None

        full_dest_path = Path(dest_path, entry.target_dir)
        if not full_dest_path.exists():
            full_dest_path.mkdir(parents=True)

        if entry.kind == 'video':
            target_file_path = self._materialize_video(source_path, full_dest_path, entry)
        else:
            raise Exception(f'Unsupported entry kind {entry.kind}')

        self._save_prompt(target_file_path, entry)

    def _materialize_video(self, source_path: PathLike[str], full_dest_path: PathLike[str], entry: DatasetEntry) -> PathLike[str]:
        target_file_name, ext = splitext(Path(source_path).name)
        args = ['ffmpeg', '-n', '-i', str(source_path), '-c:v', 'libx264', '-preset', 'veryslow']

        if entry.start_time is not None:
            target_file_name += f'_start_{entry.start_time}'
            args += ['-ss', entry.start_time]

        if entry.duration is not None:
            target_file_name += f'_len_{entry.duration}'
            args += ['-t', entry.duration]

        target_file_path = Path(full_dest_path, f'{target_file_name}{ext}')
        args.append(str(target_file_path))

        result = subprocess.run(args)
        result.check_returncode()

        return target_file_path

    def _save_prompt(self, companion_path: PathLike[str], entry: DatasetEntry):
        target_file_name, _ext = splitext(Path(companion_path))
        with open(f'{target_file_name}.txt', 'w') as f:
            f.write(entry.prompt)