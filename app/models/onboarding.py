from dataclasses import dataclass


@dataclass
class OnboardingTemplate:
    template_id: int | None
    name: str
    description: str | None


@dataclass
class OnboardingItem:
    item_id: int | None
    template_id: int
    title: str
    due_days: int | None
    status: str | None
