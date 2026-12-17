# Screening Criteria

The inclusion (IC) and exclusion (EC) criteria applied at each screening stage, as reported in Table 3 of the paper. IDs follow the paper. The tracker (`SLR Tracker.xlsx`, `Guidelines` tab) and the screening prompts use their own numbering for some stages.

## Inclusion criteria

| ID | Criterion | Stage |
|---|---|---|
| IC1 | Paper published between 2015 and 2025 | Dataset |
| IC2 | Paper is a peer-reviewed conference or journal paper | Dataset |
| IC3 | Paper is not a duplicate across multiple sources | Dataset |
| IC4 | Paper written in English based on title and abstract | Preliminary |
| IC5 | Title/abstract indicates energy efficiency or consumption in a software engineering or architecture context | Primary |
| IC6 | Title/abstract refers to solutions for energy-efficient microservices | Primary |
| IC7 | Introduction/conclusion discusses engineering energy-efficient microservices (RQ1) | Secondary |
| IC8 | Introduction/conclusion discusses measurement of energy consumption in microservices (RQ3) | Secondary |
| IC9 | Introduction/conclusion refers to solutions for energy-efficient microservices (RQ2) | Secondary |

## Exclusion criteria

| ID | Criterion | Stage |
|---|---|---|
| EC1 | Paper is a graduate thesis or project report | Dataset |
| EC2 | Paper has not been peer-reviewed | Dataset |
| EC3 | Title or abstract does not mention (cloud application or microservices) and (energy, sustainability, or green) | Preliminary |
| EC4 | Study focuses only on hardware or infrastructure energy concerns, without considering the software or microservice layer | Primary + Secondary |
| EC5 | No mention of measurement, analysis, or evaluation of energy in microservices | Primary + Secondary |
| EC6 | Paper is a secondary study (SLR or mapping study) | Primary |
| EC7 | Full text not accessible through the authors' institutional subscriptions or alternative sources (e.g., preprints) | Secondary |

## EC4: hardware and infrastructure-only studies

EC4 excludes a study when its energy contribution concerns only the hardware or infrastructure, and the software or microservice layer plays no part in it. Examples are studies on processor or server design, cooling and power supply, or data-centre facilities, and studies on virtual machine consolidation in which the hosted workload is not considered.

EC4 does not exclude a study because it measures or acts on infrastructure. A study is retained when infrastructure resources (hosts, nodes, containers) are measured or managed as part of a microservice system, for example when microservices are placed, scheduled or scaled with energy as an objective, or when the energy of hosts running microservices is attributed to services. This is why infrastructure-level measurement and infrastructure-oriented solutions appear in the results.

## EC7: full-text availability

A study was considered accessible if its full text could be obtained through the institutional subscriptions of the authors' universities (University of L'Aquila and University of Groningen), or from alternative sources such as preprints or author versions found through Google Scholar. EC7 applies only to studies whose full text could not be obtained through any of these routes.
