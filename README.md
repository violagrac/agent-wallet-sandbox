# Agent Wallet

Simulate agent spending with merchant controls, daily limits, duplicate protection and a human review queue.

## Run locally

Python 3.9 or later. No API keys or external services required.

```sh
python3 main.py
python3 -m unittest -v
```

## Local walkthrough

```sh
python3 main.py request trial1 hosting 900
python3 main.py request trial2 books 1800
python3 main.py review
python3 main.py history
```

Only books and hosting are permitted. Amounts above 1,000 simulated cents require an operator decision. Total spending is capped at 5,000 cents per UTC day. Approval rechecks the remaining budget inside a SQLite write transaction. Reusing an ID with the same inputs returns its existing status.

The default demo runs in memory. Commands use wallet.db. This single-user simulation has no payment integration, real funds or authenticated separation of roles. The interactive prompt demonstrates a workflow and cannot enforce operator identity.

## Reproduce the demo

The output below comes from the bundled synthetic examples.

```text
posted
pending
After simulated approval: denied
denied
```
