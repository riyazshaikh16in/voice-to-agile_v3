# Agile Best Practices for Requirements Engineering

## INVEST Criteria for User Stories
Every user story should meet the INVEST criteria:
- **Independent**: Stories should not depend on other stories
- **Negotiable**: Stories are not contracts; they are conversation starters
- **Valuable**: Each story must deliver value to the user or customer
- **Estimable**: The team must be able to estimate the story size
- **Small**: Stories should be small enough to complete in one sprint
- **Testable**: Stories must have clear acceptance criteria

## User Story Format
Standard format: "As a [user role], I want [action], so that [business value]"

Example: As a hospital administrator, I want to view patient admission reports, so that I can track bed occupancy rates.

## Given-When-Then Acceptance Criteria
Use Gherkin syntax for testable acceptance criteria:
- **Given**: The precondition or initial context
- **When**: The action or trigger
- **Then**: The expected outcome

Example:
- Given a registered patient exists in the system
- When the doctor searches by patient ID
- Then the patient's medical history is displayed within 3 seconds

## MoSCoW Prioritization
- **Must-have**: Critical for the current release. Without these, the product is not viable.
- **Should-have**: Important but not critical. Can be delayed if necessary.
- **Could-have**: Desirable but not necessary. Include if time permits.
- **Won't-have**: Agreed not to include in this release but may be considered later.

## Story Splitting Patterns
When stories are too large, split by:
1. Workflow steps: Split a process into individual steps
2. Business rules: Each rule becomes a story
3. Data variations: Different data types as separate stories
4. Interface types: Web, mobile, API as separate stories
5. CRUD operations: Create, Read, Update, Delete as separate stories
6. Roles/personas: Same feature for different user types

## Definition of Ready
A story is ready for sprint when it has:
- Clear acceptance criteria (Given-When-Then)
- Estimated story points
- No blocking dependencies
- UI mockups if applicable
- Test scenarios defined

## Definition of Done
A story is done when:
- Code is written and peer-reviewed
- Unit tests pass with >80% coverage
- Acceptance criteria verified
- Documentation updated
- Deployed to staging environment
