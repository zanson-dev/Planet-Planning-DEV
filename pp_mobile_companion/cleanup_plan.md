# Cleanup Plan

## Mål
Bygga mobilkomplement utan att bryta befintligt webbssystem.

## Plan
1. Inventera befintliga modeller: User, Project, WorkOrder, Assignments, Time reporting
2. Isolera mobil-API under `/api/mobile/*`
3. Låt backend vara source of truth
4. Lägg ny mobilspecifik logik i egna services
5. Bygg GPS/körjournal bakom adapterlager
6. Använd mock-provider i dev
7. Spara eventuellt ersatta moduler som `*_old`
8. Lägg till tester innan djup refaktorering
