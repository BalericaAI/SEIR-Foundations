# SEIR Foundations — Project 04 / Gate C1

## Goal
Design the multi-agent investigation runtime. The fixed standard is **CrewAI for specialist coordination, LangGraph for durable incident lifecycle, Pydantic v2 for contracts, MCP for read-only tools, and OPA for independent authorization**.

## Deliverables
- `architecture.md`: logical and ECS deployment architecture, responsibility boundaries, state machine, contracts, threat model, recovery requirements and acceptance criteria.
- `directory.md`: proposed package structure, with explicit ownership of state and agent roles.

## Student assignment
1. Read both files and identify which component is allowed to advance an incident's status.
2. Explain why a CrewAI specialist must not write financial data or set LangGraph checkpoint state.
3. Draw the trust boundaries between incident API, worker, MCP gateway, banking adapter and two PostgreSQL databases.
4. Design one denied MCP request, one lost-worker recovery test and one duplicate-event test.
5. Explain how to preserve a common `correlation_id` from the originating event to the final evidence record.
6. Complete the C1 architecture checklist before starting C2.

## Prerequisites
Existing Lab 03 / Project 04 A and B implementation packages. Live B3 identity, TLS, OPA and read-only role tests must be passed before integrating a real model-backed Crew against cloud workloads. For C1, no AWS resources or costs are required.

## Instructor note
C1 is a design gate, not proof that the CrewAI or LangGraph programs run. We intentionally do not create Jira epics for C2–C4 until planning is approved. Existing parent: M3-5; C1 story: M3-15.
