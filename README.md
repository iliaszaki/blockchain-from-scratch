# Blockchain from Scratch

A fully functional blockchain implementation in Python built from first principles — no external blockchain libraries.

## Features

- **Block structure** with SHA-256 hashing and digital signatures
- **Proof of Work** — adjustable difficulty mining
- **Proof of Stake** — raffle-based forger selection weighted by stake
- **Wallets** — RSA key pair generation, signing and verification
- **Smart contracts** — deployable on-chain code with state and write operations
- **NFT system** — minting, ownership tracking and transfers
- **P2P Node network** — dummy node and base node architecture
- **Chain validation** — full integrity check from genesis block

## Structure

```
scripts/
├── block.py              # Block definition (extends Certificate)
├── blockchain.py         # Chain management and validation
├── certificate.py        # Base signed object
├── wallet.py             # RSA key pair + signing
├── proof_of_work.py      # PoW consensus
├── proof_of_stake.py     # PoS consensus (raffle)
├── smart_contract.py     # SmartContractDefinition + WritingOperation
├── NFT.py                # NFT minting and transfers
├── node.py               # P2P node
├── stake.py              # Staking operations
├── ticket.py             # Raffle tickets for PoS
├── timestamp.py          # Timestamping
├── helpers/
│   ├── cryptography_base.py   # Hashing utilities
│   └── rsa_cryptography.py    # RSA sign/verify
└── network/
    ├── node_base.py      # Abstract node
    └── dummy_node.py     # In-memory node for testing
NFT.ipynb                 # Interactive demo
```

## Tech Stack

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)

## Run the demo

```bash
jupyter notebook NFT.ipynb
```
