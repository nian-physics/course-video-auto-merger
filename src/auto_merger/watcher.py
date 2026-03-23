from __future__ import annotations

import threading
import time
from collections.abc import Callable
from pathlib import Path

from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer

from .config import Settings
from .stability import wait_until_videos_stable
from .video_scan import is_video_file


class VideoFolderHandler(FileSystemEventHandler):
    def __init__(
        self,
        settings: Settings,
        on_stable: Callable[[Settings], None] | None = None,
    ) -> None:
        super().__init__()
        self.settings = settings
        self.on_stable = on_stable
        self._lock = threading.Lock()
        self._processing = False
        self._last_trigger_time = 0.0

    def on_created(self, event: FileSystemEvent) -> None:
        self._handle_event(event)

    def on_modified(self, event: FileSystemEvent) -> None:
        self._handle_event(event)

    def on_moved(self, event: FileSystemEvent) -> None:
        self._handle_event(event)

    def _handle_event(self, event: FileSystemEvent) -> None:
        if event.is_directory:
            return

        path = Path(event.src_path)

        if not is_video_file(path, self.settings):
            return

        now = time.time()

        with self._lock:
            if self._processing:
                print("已有任务正在等待或处理中，本次事件忽略。")
                return

            if now - self._last_trigger_time < 1.0:
                return

            self._processing = True
            self._last_trigger_time = now

        print(f"检测到视频事件：{path.name}")
        worker = threading.Thread(target=self._process_batch, daemon=True)
        worker.start()

    def _process_batch(self) -> None:
        try:
            stable_files = wait_until_videos_stable(
                self.settings.watch_folder,
                self.settings,
            )
            print("本轮稳定检测完成，文件列表如下：")
            for index, name in enumerate(stable_files, start=1):
                print(f"{index}. {name}")

            if self.on_stable is not None:
                self.on_stable(self.settings)

        except Exception as exc:
            print(f"处理过程中发生错误：{exc}")
        finally:
            with self._lock:
                self._processing = False

    def trigger_existing_batch(self) -> None:
        with self._lock:
            if self._processing:
                return
            self._processing = True

        worker = threading.Thread(target=self._process_batch, daemon=True)
        worker.start()


def start_watching(
    settings: Settings,
    on_stable: Callable[[Settings], None] | None = None,
) -> None:
    settings.watch_folder.mkdir(parents=True, exist_ok=True)

    event_handler = VideoFolderHandler(settings=settings, on_stable=on_stable)
    observer = Observer()
    observer.schedule(event_handler, str(settings.watch_folder), recursive=False)
    observer.start()

    print(f"正在监听目录：{settings.watch_folder}")

    existing_videos = [
        path for path in settings.watch_folder.iterdir()
        if is_video_file(path, settings)
    ]
    if existing_videos:
        print("启动时检测到目录中已有视频，自动开始稳定性检测...")
        event_handler.trigger_existing_batch()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("收到停止信号，正在退出监听...")
        observer.stop()

    observer.join()