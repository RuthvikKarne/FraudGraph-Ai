from dataclasses import dataclass
from typing import Protocol

@dataclass(frozen=True)
class Generation:
    text:str
    provider:str
    model:str
    input_tokens:int
    output_tokens:int

class Provider(Protocol):
    name:str
    def generate(self,prompt:str,max_output_tokens:int)->Generation:...

class ProviderUnavailable(RuntimeError):pass

class NoProvider:
    name='unavailable'
    def generate(self,prompt:str,max_output_tokens:int)->Generation:
        raise ProviderUnavailable('No language model provider is configured')
