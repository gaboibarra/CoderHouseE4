import pytest
from pydantic import ValidationError
from schemas import RAGResponse


def test_answer_valid():
    answer = RAGResponse(respuesta="Usar variables de entorno", referencias=["01_secretos.md"])
    assert answer.referencias == ["01_secretos.md"]


def test_abstention_has_no_references():
    answer = RAGResponse(respuesta="No lo sé", referencias=["01_secretos.md"])
    assert answer.referencias == []


def test_duplicate_references_collapsed():
    answer = RAGResponse(respuesta="Se usan variables", referencias=["a.md", "a.md"])
    assert answer.referencias == ["a.md"]


def test_extra_field_forbidden():
    with pytest.raises(ValidationError):
        RAGResponse(respuesta="Bien", referencias=[], secreto="valor")
