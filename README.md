# Selected work

Three projects. Each folder has its own README with the detail.

### [`research/rna-kinetic-fold`](research/rna-kinetic-fold)

An RNA secondary-structure prediction platform that folds the molecule as it
emerges from the polymerase, with elongation rates, pausing and splicing
kinetics, and predicts ensembles rather than a single minimum-free-energy
structure. Python, FastAPI, ViennaRNA, with a web interface.

Thirteen pre-registered experiments say it does not beat equilibrium folding.
E-013 puts the kinetic end state 0.06 to 0.20 F1 below plain MFE on 501 known
structures. The experiments, the eight independent audits and the ledgers are
in the repository.

### [`tools/aidetect`](tools/aidetect)

Flags the sentences in a document that read as model-written, and offers a
plainer rewrite of each. 54 markers in 14 groups feeding three stacked models,
scored in 250-word windows so the answer names passages rather than documents.
Runs locally; nothing is sent anywhere.

### [`tools/paperget`](tools/paperget)

Fetches the full text of papers you are entitled to read, for the common case
where a bot check turns away `curl` and serves a browser normally. Refuses pirate
mirrors by host, stops where payment is genuinely required, hands every CAPTCHA
to the user, and rate-limits itself.

---

Third-party data is not redistributed here; manifests and checksums travel
instead, so anything can be refetched and verified. Unpublished laboratory work,
live intellectual property, other people's code and the training text behind
`aidetect` are not included. MIT licensed.
