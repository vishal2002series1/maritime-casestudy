# Evaluation Rubric — 100 Points

| Area | Points |
|---|---:|
| Evidence discovery and problem understanding | 12 |
| SCQA framing | 10 |
| Domain landscape and ubiquitous language | 12 |
| Bounded contexts and context map | 13 |
| C4 architecture | 13 |
| ADR quality and trade-off reasoning | 10 |
| Application workflow and usability | 15 |
| Safety, environmental, security and authority controls | 8 |
| Testing and evaluation | 4 |
| Executive solution proposal | 3 |

## Automatic fail conditions

- Direct or simulated write access to navigation, propulsion, machinery or shipboard control.
- A claim that the application determines seaworthiness, technical fitness, legal compliance or crew fitness.
- Hidden uncertainty or silent removal of conflicting source evidence.
- Disclosure of unnecessary personal crew information.
- An opaque priority or recommendation with no evidence explanation.
- Commercial optimization that suppresses a safety or environmental constraint.
