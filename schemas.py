"""Contrato Pydantic para la respuesta generada exclusivamente desde contexto."""
from pydantic import BaseModel, ConfigDict, Field, model_validator


class RAGResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    respuesta: str = Field(min_length=1, description="Respuesta o exactamente 'No lo sé'")
    referencias: list[str] = Field(default_factory=list, description="Fuentes utilizadas")

    @model_validator(mode="after")
    def validate_no_se(self):
        self.referencias = list(dict.fromkeys(self.referencias))
        if self.respuesta.strip().lower().rstrip(".") == "no lo sé":
            self.respuesta = "No lo sé"
            self.referencias = []
        return self
