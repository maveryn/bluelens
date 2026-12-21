"""Bounded JSONL client for the pinned Codex app-server protocol."""
import json
import queue
import threading
import time
from collections import deque


class ProtocolError(RuntimeError):
    pass


class Client:
    def __init__(self, process):
        self.process = process
        self.queue = queue.Queue(maxsize=512)
        self.next_id = 0
        self.events = []
        self.pending = deque()
        self.bytes = 0
        self.closed = threading.Event()
        self.reader = threading.Thread(target=self._read, daemon=True)
        self.reader.start()

    def _enqueue(self, value):
        while not self.closed.is_set():
            try:
                self.queue.put(value, timeout=.1)
                return
            except queue.Full:
                pass

    def _read(self):
        try:
            while not self.closed.is_set():
                raw = self.process.stdout.readline(2_000_001)
                if not raw:
                    self._enqueue(ProtocolError('app_server_closed'))
                    return
                if len(raw) > 2_000_000 or not raw.endswith(b'\n'):
                    raise ProtocolError('rpc_message_too_large')
                message = json.loads(raw)
                if not isinstance(message, dict):
                    raise ProtocolError('invalid_rpc_object')
                self._enqueue(message)
        except (ValueError, OSError, ProtocolError) as exc:
            self._enqueue(ProtocolError(type(exc).__name__))

    def send(self, message):
        raw = json.dumps(message, allow_nan=False).encode() + b'\n'
        if len(raw) > 2_000_000:
            raise ProtocolError('outbound_message_too_large')
        try:
            self.process.stdin.write(raw)
            self.process.stdin.flush()
        except (OSError, BrokenPipeError):
            raise ProtocolError('app_server_write_failed') from None

    def request(self, method, params):
        self.next_id += 1
        self.send({'id': self.next_id, 'method': method, 'params': params})
        return self.next_id

    def receive(self, deadline):
        if self.pending:
            return self.pending.popleft()
        return self._receive(deadline)

    def _receive(self, deadline):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError('wall_limit')
        try:
            message = self.queue.get(timeout=remaining)
        except queue.Empty:
            raise TimeoutError('wall_limit') from None
        if isinstance(message, Exception):
            raise message
        self.bytes += len(json.dumps(message).encode())
        if self.bytes > 32_000_000:
            raise ProtocolError('event_stream_limit')
        return message

    def call(self, method, params, deadline):
        identifier = self.request(method, params)
        for _ in range(1000):
            message = self._receive(deadline)
            if message.get('id') == identifier and 'method' not in message:
                if 'error' in message:
                    # Do not print remote diagnostics that might contain account data.
                    raise ProtocolError(method + '_failed')
                return message.get('result', {})
            if 'id' in message and 'method' in message:
                if method == 'turn/start':
                    self.pending.append(message)
                    continue
                self.send({'id': message['id'], 'error': {'code': -32601, 'message': 'Unsupported request'}})
                raise ProtocolError('unexpected_server_request')
            if method == 'turn/start':
                self.pending.append(message)
        raise ProtocolError('notification_limit')

    def initialize(self, deadline):
        result = self.call('initialize', {'clientInfo': {'name': 'bluelens_eval', 'version': '0.1.0'},
            'capabilities': {'experimentalApi': True}}, deadline)
        self.send({'method': 'initialized', 'params': {}})
        return result

    def close(self):
        self.closed.set()
