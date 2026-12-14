import sys
from types import SimpleNamespace
import pytest
import app as m


def test_embedding_dimensions():
    assert m.check_vectors([[0.1]*768],1)==[[0.1]*768]
    with pytest.raises(ValueError): m.check_vectors([[0.1]*1536],1)
    with pytest.raises(ValueError): m.check_vectors([],1)


def test_local_provider_configuration(monkeypatch):
    seen={}
    class FakeEmbedding:
        def __init__(self,**kwargs): seen['embed']=kwargs
    class FakeChat:
        def __init__(self,**kwargs): seen['chat']=kwargs
        def invoke(self,prompt): return SimpleNamespace(content='grounded demo response')
    monkeypatch.setitem(sys.modules,'langchain_ollama',SimpleNamespace(OllamaEmbeddings=FakeEmbedding,ChatOllama=FakeChat))
    m.embed()
    assert m.chat('test')=='grounded demo response'
    assert seen['embed']['model']=='nomic-embed-text'
    assert seen['chat']['model']==m.OLLAMA_MODEL
    assert seen['chat']['base_url']==seen['embed']['base_url']==m.OLLAMA_URL
