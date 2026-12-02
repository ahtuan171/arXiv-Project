import socket
import pytest
@pytest.fixture(autouse=True)
def deny_live_network(monkeypatch):
    def denied(*args,**kwargs):raise RuntimeError('Live network disabled during review tests')
    monkeypatch.setattr(socket.socket,'connect',denied)
    monkeypatch.setattr(socket,'create_connection',denied)
