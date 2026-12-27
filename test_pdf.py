import server
from fastapi.testclient import TestClient
from pathlib import Path
def test_pdf():
 with TestClient(server.app) as c:
  raw=Path('example.pdf').read_bytes()
  assert c.post('/extract',content=raw).status_code==403
  c.headers.update({'X-Lab':'1'})
  assert c.post('/extract',content=b'invalid').status_code==422
  assert c.post('/extract',content=b'x'*500001).status_code==413
  assert 'Executive'.lower() in c.post('/extract',content=raw).json()['text'].lower()
