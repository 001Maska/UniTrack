
# UniTrack — Change Request Log
**Project:** UniTrack — Student Academic Management System  
**Course:** SEN4100 — Software Project Management  
**Document:** Milestone 3 — Change Control Board (CCB) Log  
**Status:** Draft — pending team verification  
**Last updated:** 16 December 2026

## 1. Change Control Process

Change requests are evaluated based on:
- Scope and functional requirements
- Estimated development effort
- Schedule impact
- Cost and resource implications
- Technical and quality risks

The team reviews each proposed change before approving, rejecting, or deferring it.

A merged GitHub Pull Request confirms integration into the codebase but does not, by itself, prove formal CCB authorization.

## 2. Change Request Register

| ID | Change Request | Type | Implementation | CCB Decision |
|---|---|---|---|---|
| CR-01 | GPA Calculator | Functional enhancement | Implemented | Approval not documented |
| CR-02 | Calm Workspace UI Redesign | Usability enhancement | Implemented | Approval not documented |
| CR-03 | Automated CI Quality Checks | Quality/process improvement | Implemented | Approval not documented |

## 3. Detailed Change Requests

### CR-01 — GPA Calculator

**Description:** Add GPA calculation functionality to UniTrack.

**Reason:** Extend the academic management features by enabling students to calculate their GPA within the application.

**Scope impact:** Adds grade-management and GPA calculation functionality.

**Schedule impact:** Additional development and testing work; actual hours and dates to be confirmed.

**Cost impact:** Additional effort within the project; incremental cost not separately recorded.

**Risks:**
- Incorrect grade-point calculations
- Inconsistent input validation
- Inaccurate GPA display

**Mitigation:** Functional and input-validation tests.

**Implementation status:** Implemented.

**Evidence:** README documentation updated in commit `9cd07eb`.

**CCB decision:** Not verified.

**Decision date:** Not recorded.

**Approver(s):** Not recorded.

### CR-02 — Calm Workspace UI Redesign

**Description:** Redesign the UniTrack user interface with consistent layouts, navigation and shared visual components.

**Reason:** Improve the usability and consistency of the existing application.

**Scope impact:** Changes presentation, templates, CSS and some supporting view context.

**Schedule impact:** Required UI development and regression testing; actual effort to be confirmed.

**Cost impact:** Development and testing effort; incremental cost not separately recorded.

**Risks:**
- Layout regressions
- Broken forms or navigation
- Inconsistent presentation between pages

**Mitigation:** Regression tests, code review and usability testing.

**Implementation status:** Implemented and merged.

**Evidence:** GitHub Pull Request #2, merge commit `c18f22c`.

**CCB decision:** Not verified.

**Decision date:** Not recorded.

**Approver(s):** Not recorded.

### CR-03 — Automated CI Quality Checks

**Description:** Introduce automated linting, Django checks, test execution and coverage enforcement through GitHub Actions.

**Reason:** Improve repeatability and detect quality problems before code integration.

**Scope impact:** Adds CI workflow configuration, linting rules and supporting fixes.

**Schedule impact:** Required workflow development, configuration and troubleshooting; actual hours to be confirmed.

**Cost impact:** Implementation effort; monetary impact not separately recorded.

**Risks:**
- False failures caused by configuration problems
- Dependency incompatibilities
- Pull Requests blocked by failing checks

**Mitigation:** Test the workflow, pin dependencies and address legitimate findings.

**Implementation status:** Implemented and merged.

**Evidence:** GitHub Pull Request #5, merge commit `5f4ce00`.

**CCB decision:** Not verified.

**Decision date:** Not recorded.

**Approver(s):** Not recorded.

## 4. CCB Decision Register

| CR ID | Decision | Decision Date | Reviewer / CCB Members | Supporting Evidence |
|---|---|---|---|---|
| CR-01 | Pending verification | Not recorded | Not recorded | README reference |
| CR-02 | Pending verification | Not recorded | Not recorded | PR #2 |
| CR-03 | Pending verification | Not recorded | Not recorded | PR #5 |

## 5. Follow-up Actions

1. Review all three change requests with the project team.
2. Verify whether approval was granted before implementation.
3. Record actual decision dates, reviewers and supporting evidence where available.
4. For any changes not formally approved beforehand, record a current retrospective review decision without backdating it.
5. Confirm schedule and effort impacts using sprint records or timesheets where available.

## 6. References

- CR-01: Commit `9cd07eb`
- CR-02: https://github.com/001Maska/UniTrack/pull/2
- CR-03: https://github.com/001Maska/UniTrack/pull/5
