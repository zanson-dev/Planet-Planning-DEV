from abc import ABC, abstractmethod


class BaseGpsAdapter(ABC):
    @abstractmethod
    def fetch_events(self) -> list[dict]:
        raise NotImplementedError
