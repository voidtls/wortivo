# -*- coding: utf-8 -*-
"""
DEUTSCH FAST TRACK — локальный сервер для Windows (вызывается из START_WINDOWS.bat; работает и в Linux/macOS).

  python start_server.py [--dir ПАПКА_DIST] [--port-from 8080] [--port-to 8099] [--host localhost] [--no-browser]

Что делает:
  1. Находит папку сборки (по умолчанию dist рядом с этим файлом) и проверяет, что в ней есть index.html.
  2. Ищет свободный порт 8080…8099: порт считается занятым, если на нём кто-то отвечает (127.0.0.1 или ::1)
     или его не удаётся занять. Проверка и занятие — одна операция (bind), без гонки «проверил — занял».
  3. Запускает HTTP-сервер только на 127.0.0.1 (из сети компьютера не виден). Правильные MIME-типы задаются явно
     (в Windows реестр иногда подменяет тип .js на text/plain, и браузер отказывается запускать модули).
  4. Ждёт, пока сервер действительно отдаёт index.html этой сборки, и только потом открывает браузер.

Прогресс ученика хранится в браузере и привязан к адресу (хост + порт). Поэтому адрес по умолчанию —
http://localhost:8080/ (так R1 запускался по README). Если 8080 занят, будет выбран другой порт, но тогда
прогресс с 8080 на новом адресе не виден — скрипт об этом предупреждает.
Права администратора не нужны, ничего не скачивается.
"""
from __future__ import annotations

import argparse
import http.server
import os
import socket
import socketserver
import sys
import threading
import time
import urllib.request
import webbrowser
from functools import partial

MIN_PYTHON = (3, 7)
DEFAULT_PORT = 8080

MIME = {
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".mjs": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json",
    ".webmanifest": "application/manifest+json",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".ico": "image/x-icon",
    ".txt": "text/plain; charset=utf-8",
    ".wasm": "application/wasm",
}
NO_CACHE = {"/", "/index.html", "/sw.js", "/manifest.webmanifest"}


def say(text: str = "") -> None:
    try:
        print(text, flush=True)
    except UnicodeEncodeError:  # консоль не в UTF-8 — не падать из-за вывода
        sys.stdout.buffer.write((text + "\n").encode("utf-8", "replace"))
        sys.stdout.flush()


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, **MIME}

    def end_headers(self) -> None:
        # Страница и service worker — всегда с проверкой: после замены файлов новой версией не взять старые.
        if self.path.split("?", 1)[0] in NO_CACHE:
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002 — сигнатура базового класса
        if len(args) >= 2 and str(args[1])[:1] in ("4", "5") and str(args[1]) != "404":
            sys.stderr.write("[сервер] %s\n" % (format % args))


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    # В Windows SO_REUSEADDR позволяет занять порт, который уже слушает другая программа, — там его не включаем,
    # а включаем SO_EXCLUSIVEADDRUSE. В Linux/macOS SO_REUSEADDR нужен, чтобы порт не «застревал» после перезапуска.
    allow_reuse_address = os.name != "nt"

    def server_bind(self) -> None:
        if os.name == "nt" and hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def someone_listens(port: int) -> bool:
    """На порту уже кто-то отвечает (IPv4 или IPv6 loopback) — браузер по адресу localhost может попасть к нему."""
    for family, addr in ((socket.AF_INET, ("127.0.0.1", port)), (socket.AF_INET6, ("::1", port, 0, 0))):
        try:
            with socket.socket(family, socket.SOCK_STREAM) as s:
                s.settimeout(0.3)
                if s.connect_ex(addr) == 0:
                    return True
        except OSError:
            continue  # IPv6 выключен и т. п.
    return False


def looks_like_dft(port: int) -> bool:
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/" % port, timeout=1.5) as r:
            return b"Deutsch Fast Track" in r.read(65536)
    except Exception:
        return False


def bind_first_free(directory: str, port_from: int, port_to: int) -> Server | None:
    handler = partial(Handler, directory=directory)
    for port in range(port_from, port_to + 1):
        if someone_listens(port):
            continue
        try:
            return Server(("127.0.0.1", port), handler)
        except OSError:
            continue
    return None


def wait_ready(port: int, index_bytes: bytes, timeout: float = 10.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen("http://127.0.0.1:%d/" % port, timeout=2) as r:
                if r.status == 200 and r.read() == index_bytes:
                    return True
        except Exception:
            pass
        time.sleep(0.1)
    return False


def main(argv: list[str] | None = None) -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description="DEUTSCH FAST TRACK: локальный сервер")
    ap.add_argument("--dir", default=os.path.join(here, "dist"), help="папка сборки (по умолчанию dist рядом со скриптом)")
    ap.add_argument("--port-from", type=int, default=DEFAULT_PORT)
    ap.add_argument("--port-to", type=int, default=8099)
    ap.add_argument("--host", default="localhost", help="имя в адресе браузера: localhost (как в R1) или 127.0.0.1")
    ap.add_argument("--no-browser", action="store_true", help="не открывать браузер (для проверки)")
    ap.add_argument("--allow-other-port", action="store_true", help="если основной порт занят, сразу взять следующий свободный")
    args = ap.parse_args(argv)

    if sys.version_info < MIN_PYTHON:
        say("Нужен Python 3.7 или новее, а найден %d.%d. Установите свежий Python с https://www.python.org/downloads/" % sys.version_info[:2])
        return 3

    directory = os.path.abspath(args.dir)
    index = os.path.join(directory, "index.html")
    if not os.path.isfile(index):
        say("Не найдена папка сайта: %s" % directory)
        say("Файл START_WINDOWS.bat должен лежать рядом с папкой dist (распакуйте архив целиком, не открывайте его из ZIP).")
        return 2
    with open(index, "rb") as f:
        index_bytes = f.read()

    # Прогресс привязан к адресу (origin = хост + порт). Молча переходить на другой порт нельзя:
    # ученик увидит пустой профиль (аудит 0.2.0 A-09). Порт меняем только с явного согласия.
    port_from = args.port_from
    while someone_listens(port_from) and port_from == args.port_from and not args.allow_other_port:
        say("ВНИМАНИЕ: порт %d уже занят." % args.port_from)
        if looks_like_dft(args.port_from):
            say("  На нём уже работает DEUTSCH FAST TRACK — вероятно, старая версия в другом окне.")
        say("  Прогресс хранится в браузере отдельно для каждого адреса: на другом порту прогресс")
        say("  с адреса http://%s:%d/ виден НЕ будет." % (args.host, args.port_from))
        say("  Закройте другое окно сервера и нажмите Enter, чтобы повторить.")
        say("  Введите Д и Enter, чтобы всё же запустить на другом порту (прогресс переносится резервной копией).")
        try:
            ans = input("> ").strip().lower()
        except EOFError:
            say("Нет ввода — останавливаюсь, чтобы не открыть сайт с пустым прогрессом.")
            return 6
        if ans in ("д", "да", "y", "yes"):
            port_from = args.port_from + 1
        say()

    server = bind_first_free(directory, port_from, args.port_to)
    if server is None:
        say("Все порты %d–%d заняты. Закройте другие локальные серверы (или перезагрузите компьютер) и запустите снова." % (args.port_from, args.port_to))
        return 4
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    url = "http://%s:%d/" % (args.host, port)
    if not wait_ready(port, index_bytes):
        say("Сервер не ответил за 10 секунд. Проверьте антивирус/брандмауэр и запустите снова.")
        server.shutdown()
        return 5

    say("DEUTSCH FAST TRACK запущен: %s" % url)
    say("Папка сайта: %s" % directory)
    say("Не закрывайте это окно, пока занимаетесь. Остановить сервер: закрыть окно или нажать Ctrl+C.")
    if not args.no_browser:
        if not webbrowser.open(url):
            say("Браузер открыть не удалось — откройте адрес вручную: %s" % url)
    try:
        while thread.is_alive():
            thread.join(0.5)
    except KeyboardInterrupt:
        say("Остановка сервера…")
    finally:
        server.shutdown()
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
