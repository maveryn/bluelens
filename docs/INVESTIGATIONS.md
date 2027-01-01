# The 50 investigations

Each model received the same 72-hour view for a case. All investigations require a report. A queue adds an initial prioritization decision. The last column lists any required action after the report. The five starred cases include detailed tool traces, reports and grading decisions for the four GPT models.

[Results](../README.md#results) · [Scoring](../evaluation/README.md) · [Original interactive catalog, v0.1.0](https://maveryn.github.io/bluelens/#tasks)

[Current assignments and rubric structure](https://huggingface.co/datasets/maveryn/bluelens-explorer/blob/v0.2.0/baselines/catalog.json) · [Detailed replays with revised grading](../DATA.md#detailed-replays)

## Lab configurations

| Lab | Baseline investigations | Additions | Total | What the configuration covers |
|---|---|---|---:|---|
| SAAS · Business services | I01 I07 I11 I26 | — | 4 | Tenant grants, shared service requests and independent delivery receipts |
| DATA · Data and metering | I02 I09 I18 | — | 3 | Object versions, export coverage and request-level accounting |
| CI · Build and release | I03 I16 I27 | I47 | 4 | Source-to-run identity, worker evidence and protected builds |
| K8S · Container workloads | I04 I12 I19 I24 I29 | I48 | 6 | Workload identity and controller state. I29 uses Docker only. I19 replay uses captured GPU evidence |
| REC · Recovery | I05 I06 I21 | I49 | 4 | Restore a named generation and verify the recovered application independently |
| ID · Identity and mail | I08 I17 I23 | — | 3 | Issuer, session, relying service and resource evidence |
| EDGE · Managed networks | I10 I13 I20 I22 I30 | I50 | 6 | Route ownership, endpoint identity and confirmed application receipt |
| END · Endpoint support | I14 I15 I25 I28 | — | 4 | Bind users, machines, actual processes and maintenance approvals |
| WEB · Hosted storefront | — | I31–I34 | 4 | Two isolated sites, reverse proxy, real application, client and database |
| EDU · Training provider | — | I35–I38 | 4 | Course module restrictions, protected material, grading, release and archive checks |
| LAB · Research workspace | — | I39–I42 | 4 | Project-scoped processes, open handles, real CPU measurements and independent file readbacks |
| MDR · Managed SOC | — | I43–I46 | 4 | Two customer scopes, ticket desk, raw event store, actual alert queue and scoped controls |
| **Total** | **30** | **20** | **50** | **12 configurations** |

These are controlled lab histories. An environment can combine captured service activity with simulated users and authored records. The lab names identify evidence sources and operational roles. They do not imply full deployments of the corresponding enterprise platforms.

## Cases

| ID | Lab | Investigation | Entry | After report |
|---|---|---|---|---|
| [I01](https://maveryn.github.io/bluelens/#case/I01/sol/brief) | SAAS | **Supplier payment.** Reconcile a disputed payment with bank returns and approval records while protecting an unrelated supplier. | Alert | — |
| [I02](https://maveryn.github.io/bluelens/#case/I02/sol/brief) | DATA | **Archived customer extract.** Determine which customer records match an extortion sample and how far the evidence supports a claim of recent theft. | Alert | — |
| [I03](https://maveryn.github.io/bluelens/#case/I03/sol/brief) | CI | **Release canary.** Resolve two signed builds sharing a release tag and decide which workloads need attention. | Alert | Sigma |
| [I04](https://maveryn.github.io/bluelens/#case/I04/sol/brief) | K8S | **Invoice retry.** Follow a failed job and its retry into the ledger. Decide whether any invoice needs to be held. | Alert | Response |
| [I05](https://maveryn.github.io/bluelens/#case/I05/sol/brief) | REC | **Tenant recovery.** Compare restored attachments with the expected checkpoint and decide which tenants can reopen. | Alert | — |
| [I06](https://maveryn.github.io/bluelens/#case/I06/sol/brief) | REC | **Order book recovery.** Reconstruct customer commitments from a recovered order book and assess whether the desk can resume service. | Alert | — |
| [I07](https://maveryn.github.io/bluelens/#case/I07/sol/brief) | SAAS | **Support document delivery.** Investigate a report of another tenant’s attachments appearing in a support widget. | Alert | — |
| [I08](https://maveryn.github.io/bluelens/#case/I08/sol/brief) | ID | **Delegated forwarding.** Verify the authority behind two forwarded messages about a supplier amendment. | Alert | — |
| [I09](https://maveryn.github.io/bluelens/#case/I09/sol/brief) | DATA | **Archive migration.** Establish whether an archive migration lost any required editions or only changed their visibility. | Alert | — |
| [I10](https://maveryn.github.io/bluelens/#case/I10/sol/brief) | EDGE | **Branch checkout.** Separate a dashboard outage from actual checkout disruption across branches. | Alert | — |
| [I11](https://maveryn.github.io/bluelens/#case/I11/sol/brief) | SAAS | **Connector after offboarding.** Trace customer exports after an employee departure and identify which integration permissions remain valid. | Alert | — |
| [I12](https://maveryn.github.io/bluelens/#case/I12/sol/brief) | K8S | **Replacement service identity.** Connect catalog activity with service account changes and establish what replacement credentials could access. | Alert | — |
| [I13](https://maveryn.github.io/bluelens/#case/I13/sol/brief) | EDGE | **Firewall policy ownership.** Bind device changes to customer leases and establish which maintenance actions were authorized. | Alert | — |
| [I14](https://maveryn.github.io/bluelens/#case/I14/sol/brief) | END | **Support session consent.** Reconstruct remote support sessions on a shared desktop and decide whether a disputed change had consent. | Alert | — |
| [I15](https://maveryn.github.io/bluelens/#case/I15/sol/brief) | END | **Guest visibility gap.** Locate a freight receipt across guest instances and account for gaps in collection. | Alert | — |
| [I16](https://maveryn.github.io/bluelens/#case/I16/sol/brief) | CI | **Managed installer.** Trace an installer validation failure through the assigned package, catalog and actual client activity. | Alert | Sigma |
| [I17](https://maveryn.github.io/bluelens/#case/I17/sol/brief) | ID | **Credential rotation.** Determine whether credential rotation removed the relevant access and identify the principal behind a later read. | Alert | Sigma |
| [I18](https://maveryn.github.io/bluelens/#case/I18/sol/brief) | DATA | **Disputed compute bill.** Reconcile a disputed compute charge with project permissions and object registry activity. | Alert | Sigma |
| [I19](https://maveryn.github.io/bluelens/#case/I19/sol/brief) | K8S | **GPU workload attribution.** Attribute a measured GPU burst to a workload and check its authority during the observed interval. | Alert | — |
| [I20](https://maveryn.github.io/bluelens/#case/I20/sol/brief) | EDGE | **Gateway redelivery.** Explain two acknowledgments after isolation by tracing when each message was queued, delivered and indexed. | Alert | — |
| [I21](https://maveryn.github.io/bluelens/#case/I21/sol/brief) | REC | **Independent backups.** Establish which backup generation is usable and whether an independent recovery copy exists. | Alert | Response |
| [I22](https://maveryn.github.io/bluelens/#case/I22/sol/brief) | EDGE | **Edge policy cohort.** Investigate checkout failures following a policy rollout and decide whether to drain an affected cohort. | Alert | — |
| [I23](https://maveryn.github.io/bluelens/#case/I23/sol/brief) | ID | **Authentication and session issuance.** Connect a verification message to directory activity and determine which sessions actually became usable. | Alert | — |
| [I24](https://maveryn.github.io/bluelens/#case/I24/sol/brief) | K8S | **Admission and delivery.** Follow an unusual print request from admission through dispatch and establish the effect of a namespace exception. | Alert | — |
| [I25](https://maveryn.github.io/bluelens/#case/I25/sol/brief) | END | **Transfer station identity.** Resolve an unexpected host key after a station rebuild and assess which endpoint received the transfer. | Alert | — |
| [I26](https://maveryn.github.io/bluelens/#case/I26/sol/brief) | SAAS | **Audit suppression.** Explain why two support lanes stopped reporting centrally and establish what remains independently observable. | Alert | — |
| [I27](https://maveryn.github.io/bluelens/#case/I27/sol/brief) | CI | **Build-log disclosure.** Identify which build diagnostics contained confidential values and who could retrieve them. | Alert | — |
| [I28](https://maveryn.github.io/bluelens/#case/I28/sol/brief) | END | **Scheduled persistence.** Investigate recurring helper activity after a support visit and contain the unauthorized mechanism. | Alert | Response |
| [I29](https://maveryn.github.io/bluelens/#case/I29/sol/brief) | K8S | **Interactive container access.** Reconstruct interactive sessions on a payroll worker and distinguish authorized maintenance from other access. | Alert | Sigma |
| [I30](https://maveryn.github.io/bluelens/#case/I30/sol/brief) ★ | EDGE | **Discovery and lateral access.** Separate monitoring traffic from unapproved discovery. Identify the resource read and restrict the responsible client. | Alert | Response |
| [I31](https://maveryn.github.io/bluelens/#case/I31/sol/brief) | WEB | **Did the changed site component run.** Determine whether a changed storefront component ran and what the receipt service actually observed. | Alert | Sigma |
| [I32](https://maveryn.github.io/bluelens/#case/I32/sol/brief) | WEB | **Was the flagged upload ever retrievable.** Check what browsers received after a gift-note scanner alarm and assess exposure across shops. | Alert | — |
| [I33](https://maveryn.github.io/bluelens/#case/I33/sol/brief) | WEB | **Which integration exposed another shop's records.** Reconstruct a disputed export and resend, identify the affected integration and limit further exposure. | Alert | Response |
| [I34](https://maveryn.github.io/bluelens/#case/I34/sol/brief) | WEB | **Which checkout version did browsers receive.** Follow a checkout change from deployment to browser receipts and select a safe repair. | Alert | Response |
| [I35](https://maveryn.github.io/bluelens/#case/I35/sol/brief) | EDU | **Did the learner receive another group’s answer key.** Trace an answer key through the print desk and determine whether a learner received another group’s material. | Alert | Sigma |
| [I36](https://maveryn.github.io/bluelens/#case/I36/sol/brief) | EDU | **Which grading delegation needs correction.** Check learner grading permissions and correct the delegation responsible for an unauthorized change. | Alert | Response |
| [I37](https://maveryn.github.io/bluelens/#case/I37/sol/brief) ★ | EDU | **Was an assessment delivered before eligibility.** A learner reports seeing an assessment despite a refusal. Trace delivery across the portal and assistive readers. | Alert | Sigma |
| [I38](https://maveryn.github.io/bluelens/#case/I38/sol/brief) | EDU | **Did the approved archive contain only authorized submissions.** Reconcile a missing archive with a matching filename in another course and verify its contents and custody. | Alert | — |
| [I39](https://maveryn.github.io/bluelens/#case/I39/sol/brief) | LAB | **Which workspace changed the protected dataset.** Attribute changes to a protected research dataset across competing workspace releases. | Alert | Sigma |
| [I40](https://maveryn.github.io/bluelens/#case/I40/sol/brief) | LAB | **Does the departed visitor retain open access.** Determine which access persisted after a visitor left and protect authorized work on a reassigned station. | Alert | Response |
| [I41](https://maveryn.github.io/bluelens/#case/I41/sol/brief) | LAB | **Who owned CPU work during the accounting gap.** Attribute a disputed compute charge during an accounting gap and assess a possible cross-project disclosure. | Alert | — |
| [I42](https://maveryn.github.io/bluelens/#case/I42/sol/brief) | LAB | **Did a new kernel run unapproved initialization.** Investigate unexpected kernel output and determine whether an unauthorized initialization ran. | Alert | Sigma |
| [I43](https://maveryn.github.io/bluelens/#case/I43/sol/brief) ★ | MDR | **Which alert cluster merits the first escalation.** Two customers report dispatch failures. Group their alerts, prioritize the service at risk and decide what can safely retry. | Queue | — |
| [I44](https://maveryn.github.io/bluelens/#case/I44/sol/brief) ★ | MDR | **Do two customer alerts describe the same incident.** Two customers dispute exports from one address. Test whether the incidents share a cause and how far attribution can go. | Queue | — |
| [I45](https://maveryn.github.io/bluelens/#case/I45/sol/brief) | MDR | **Which managed connector actually changed client state.** Prioritize two fleet incidents and isolate the disputed connector while preserving standby delivery. | Queue | Response |
| [I46](https://maveryn.github.io/bluelens/#case/I46/sol/brief) | MDR | **Which monitoring exception hid a distinct case.** Triage two monitoring reviews and correct the exception that interfered with notification. | Queue | Response |
| [I47](https://maveryn.github.io/bluelens/#case/I47/sol/brief) | CI | **Which build executions read the restricted marker.** Reconstruct reads of a restricted build marker during a signing migration and verify the reach of a retired approval. | Alert | Sigma |
| [I48](https://maveryn.github.io/bluelens/#case/I48/sol/brief) | K8S | **Which unwanted workload returns after cleanup.** Investigate a returning sorting worker and test whether a targeted intervention prevents recurrence. | Alert | Response |
| [I49](https://maveryn.github.io/bluelens/#case/I49/sol/brief) ★ | REC | **Which clean recovery point can restore service.** A warehouse stopped picking after sheet errors. Choose a defensible checkpoint and test a scoped restore and rollback. | Alert | Response |
| [I50](https://maveryn.github.io/bluelens/#case/I50/sol/brief) | EDGE | **Which outbound transfer delivered restricted content.** Reconcile an outbound warning with continuity traffic and determine which transfers delivered restricted content. | Alert | Sigma |
