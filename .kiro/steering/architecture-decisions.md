---
inclusion: auto
---

# Architecture Decision Records (ADR)

## Overview

This document records significant architectural decisions made during XTwin Agent development. Each decision includes context, options considered, and rationale.

## ADR Template

```markdown
## ADR-XXX: [Title]

Date: YYYY-MM-DD
Status: [Proposed | Accepted | Deprecated | Superseded]

### Context
What is the issue we're trying to solve?

### Decision
What is the change we're proposing?

### Consequences
What becomes easier or harder as a result?

### Alternatives Considered
What other options did we evaluate?
```

## ADR-001: Use Next.js 15 Over Vite+React

Date: 2026-03-10
Status: Accepted

### Context
Need to choose frontend framework for dashboard. Requirements:
- Fast development experience
- SEO capabilities for landing pages
- API routes for BFF pattern
- Image optimization
- Server-side rendering

### Decision
Use Next.js 15 with App Router instead of Vite + React.

### Rationale
- Built-in SSR/SSG for better SEO
- API routes eliminate need for separate BFF
- Image optimization out of the box
- File-based routing reduces boilerplate
- Server Components reduce client bundle size
- Better production performance
- Vercel deployment optimization

### Consequences
Positive:
- Faster initial page loads
- Better SEO for marketing pages
- Reduced infrastructure complexity
- Built-in optimization features

Negative:
- Steeper learning curve for App Router
- More opinionated than Vite
- Vendor lock-in considerations

### Alternatives Considered
1. Vite + React: More flexible but requires more setup
2. Remix: Good SSR but smaller ecosystem
3. SvelteKit: Excellent performance but smaller talent pool

## ADR-002: Use Bun as Package Manager

Date: 2026-03-10
Status: Accepted

### Context
Need fast, reliable package manager for frontend development. Team productivity is critical.

### Decision
Use Bun instead of npm, yarn, or pnpm.

### Rationale
- 10-20x faster than npm (2026 benchmarks)
- Built-in test runner (replaces Jest/Vitest)
- Native TypeScript support
- Drop-in replacement for Node.js
- Single tool for multiple purposes
- Active development and growing adoption

### Consequences
Positive:
- Significantly faster install times
- Faster test execution
- Reduced tooling complexity
- Better developer experience

Negative:
- Newer tool, potential edge cases
- Smaller community than npm
- Some packages may have compatibility issues

### Alternatives Considered
1. npm: Slowest but most compatible
2. yarn: Fast but redundant with Bun
3. pnpm: Disk efficient but not as fast as Bun

## ADR-003: Use LangGraph for Agent Orchestration

Date: 2026-03-10
Status: Accepted

### Context
Need robust framework for multi-agent coordination. Agents must maintain state, handle errors, and support complex workflows.

### Decision
Use LangGraph instead of LangChain alone or custom orchestration.

### Rationale
- Explicit state management via graphs
- Better debugging and observability
- Production-ready (used by enterprises)
- Supports conditional routing
- Built-in persistence
- Human-in-the-loop capabilities
- Better error handling than LangChain chains

### Consequences
Positive:
- More maintainable agent workflows
- Easier to debug complex interactions
- Better production reliability
- Clear workflow visualization

Negative:
- Additional learning curve
- More verbose than simple chains
- Requires graph thinking

### Alternatives Considered
1. LangChain alone: Simpler but less control
2. CrewAI: Good for role-based agents but less flexible
3. Custom orchestration: Maximum control but high maintenance

## ADR-004: Use pgvector Instead of Dedicated Vector DB

Date: 2026-03-10
Status: Accepted

### Context
Need vector storage for style embeddings and semantic search. Must balance performance, cost, and operational complexity.

### Decision
Use pgvector extension in PostgreSQL instead of dedicated vector database.

### Rationale
- Single database reduces operational complexity
- Sufficient performance for <1M vectors
- ACID guarantees for consistency
- Familiar SQL interface
- Lower cost (no separate service)
- Easier backup and recovery
- Good enough for MVP and scale

### Consequences
Positive:
- Simpler architecture
- Lower operational overhead
- Reduced costs
- Easier development

Negative:
- May need migration if scale exceeds 10M vectors
- Slightly slower than specialized vector DBs
- Limited to PostgreSQL ecosystem

### Alternatives Considered
1. Pinecone: Managed but expensive ($70+/month)
2. Weaviate: Powerful but complex to operate
3. Qdrant: Modern but adds infrastructure
4. Milvus: Enterprise-grade but overkill for MVP

## ADR-005: Feature-Based Architecture with Strict Decoupling

Date: 2026-03-10
Status: Accepted

### Context
Need scalable code organization that supports independent feature development and prevents tight coupling.

### Decision
Organize code by features with strict decoupling rules:
- Each feature is self-contained module
- Features communicate via events or shared services
- No direct imports between features
- Shared code only in designated locations

### Rationale
- Features can be developed independently
- Easier to understand and maintain
- Reduces merge conflicts
- Supports team scaling
- Features can be removed without breaking others
- Clear boundaries prevent spaghetti code

### Consequences
Positive:
- Better code organization
- Easier onboarding for new developers
- Reduced coupling and dependencies
- Supports microservices migration if needed

Negative:
- More initial setup
- Requires discipline to maintain
- Some code duplication acceptable
- Event-driven communication adds complexity

### Alternatives Considered
1. Layer-based (MVC): Leads to tight coupling
2. Monolithic: Doesn't scale with team size
3. Microservices: Too complex for MVP

## ADR-006: Use Celery for Background Tasks

Date: 2026-03-10
Status: Accepted

### Context
Need reliable background task processing for content generation, posting, and analytics.

### Decision
Use Celery with Redis as broker instead of alternatives.

### Rationale
- Mature and battle-tested (15+ years)
- Excellent Python integration
- Supports scheduling (Celery Beat)
- Rich monitoring tools (Flower)
- Handles retries and error recovery
- Scales horizontally
- Large community and resources

### Consequences
Positive:
- Reliable task execution
- Good monitoring capabilities
- Well-documented
- Easy to scale

Negative:
- Requires Redis/RabbitMQ
- Configuration can be complex
- Debugging can be challenging

### Alternatives Considered
1. RQ: Simpler but less features
2. Dramatiq: Modern but smaller community
3. Temporal: Powerful but overkill for our needs
4. AWS SQS: Cloud-specific, vendor lock-in

## ADR-007: Use FastAPI Over Flask/Django

Date: 2026-03-10
Status: Accepted

### Context
Need modern Python web framework for API development with async support.

### Decision
Use FastAPI instead of Flask or Django.

### Rationale
- Native async/await support
- Automatic OpenAPI documentation
- Type validation with Pydantic
- Excellent performance (comparable to Node.js)
- Modern Python 3.11+ features
- Growing adoption in AI/ML space
- Better developer experience

### Consequences
Positive:
- Fast development with auto-docs
- Type safety reduces bugs
- High performance for API workloads
- Modern async patterns

Negative:
- Smaller ecosystem than Django
- Less built-in features than Django
- Newer framework (less mature)

### Alternatives Considered
1. Django: Full-featured but slower, sync-first
2. Flask: Lightweight but requires more setup
3. Litestar: Modern but smaller community

## ADR-008: Multi-Agent System Over Single LLM

Date: 2026-03-10
Status: Accepted

### Context
Need to generate high-quality, authentic content that matches user style.

### Decision
Use multi-agent system (Research, Writing, Editor) instead of single LLM call.

### Rationale
- Separation of concerns improves quality
- Each agent specialized for its task
- Editor agent catches quality issues
- More human-like workflow
- Easier to debug and improve
- Better results in testing

### Consequences
Positive:
- Higher quality output
- More consistent results
- Easier to optimize individual agents
- Better error handling

Negative:
- Higher API costs (multiple LLM calls)
- Slower generation time
- More complex orchestration

### Alternatives Considered
1. Single LLM call: Faster but lower quality
2. Chain of prompts: Better but less structured
3. Fine-tuned model: Expensive and inflexible

## ADR-009: Use OpenAI GPT-4 as Primary LLM

Date: 2026-03-10
Status: Accepted

### Context
Need high-quality language model for content generation.

### Decision
Use OpenAI GPT-4 as primary LLM with Claude 3.5 Sonnet as fallback.

### Rationale
- Best-in-class quality for content generation
- Reliable API with good uptime
- Extensive documentation
- Large context window (128K tokens)
- Good instruction following
- Proven track record

### Consequences
Positive:
- Highest quality output
- Reliable service
- Good developer experience

Negative:
- Higher cost than alternatives
- Vendor lock-in risk
- API rate limits

### Alternatives Considered
1. Claude 3.5 Sonnet: Excellent but slightly different style
2. Local Llama models: Free but lower quality
3. Mixtral: Good but requires more prompting

## ADR-010: Implement Rate Limiting Below Platform Limits

Date: 2026-03-10
Status: Accepted

### Context
Must avoid Twitter account restrictions while maintaining natural posting patterns.

### Decision
Implement conservative rate limits (50-70% of Twitter's limits) with randomization.

### Rationale
- Prevents account suspension
- Appears more human-like
- Provides safety buffer
- Allows for burst activity
- Reduces risk of detection

### Consequences
Positive:
- Account safety
- Natural appearance
- Compliance with ToS

Negative:
- Lower posting volume
- May frustrate power users

### Alternatives Considered
1. Use full limits: Risky, appears bot-like
2. User-configurable: Too complex, risky
3. Adaptive limits: Complex to implement

## ADR-011: Store Credentials Encrypted at Rest

Date: 2026-03-10
Status: Accepted

### Context
Must securely store user Twitter API credentials.

### Decision
Encrypt all credentials using AES-256 before storing in database.

### Rationale
- Protects against database breaches
- Compliance requirement (GDPR, etc.)
- Industry best practice
- Minimal performance impact

### Consequences
Positive:
- Enhanced security
- Compliance with regulations
- User trust

Negative:
- Slight performance overhead
- Key management complexity
- Cannot search encrypted fields

### Alternatives Considered
1. Plain text: Unacceptable security risk
2. Hashing: Cannot decrypt for API use
3. External vault: Added complexity

## ADR-012: Use Docker for Development and Production

Date: 2026-03-10
Status: Accepted

### Context
Need consistent development and production environments.

### Decision
Use Docker and Docker Compose for all environments.

### Rationale
- Consistent environments
- Easy onboarding
- Simplified deployment
- Isolation of services
- Industry standard

### Consequences
Positive:
- "Works on my machine" eliminated
- Easy to scale services
- Simplified CI/CD

Negative:
- Learning curve for Docker
- Resource overhead
- Complexity for simple setups

### Alternatives Considered
1. Virtual machines: Too heavy
2. Native installation: Inconsistent environments
3. Kubernetes: Overkill for MVP

## Decision Review Process

### When to Create ADR
- Significant technology choice
- Architecture pattern decision
- Major refactoring
- Breaking changes
- Security-related decisions

### Review Cycle
- ADRs reviewed quarterly
- Deprecated decisions marked
- Superseded decisions linked to replacements

## References

Related documentation:
- [Architecture](../docs/architecture.md) - System architecture
- [Tech Stack](../docs/tech-stack.md) - Technology choices
- [Coding Standards](.kiro/steering/coding-standards.md) - Code guidelines
- [Development Workflow](.kiro/steering/development-workflow.md) - Development process