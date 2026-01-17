from web3 import Web3
from eth_account import Account
import sys

# =========================================================
# CONFIG
# =========================================================
RPC_URL = ""
PRIVATE_KEY = ""  # ⚠️ ROTATE
CHAIN_ID = 10  # optmism

CONTRACT_ADDRESS = Web3.to_checksum_address(
    ""
)

# =========================================================
# ABI (FULL UPDATED)
# =========================================================

ABI = [
    # ---------------- CORE ----------------
    {
        "type": "function",
        "name": "oracleSwapETHToUSD",
        "stateMutability": "nonpayable",
        "inputs": [
            {"name": "to", "type": "address"},
            {"name": "ethAmountWei", "type": "uint256"},
            {"name": "ref", "type": "string"}
        ],
        "outputs": []
    },
    {
        "type": "function",
        "name": "bridgeOut",
        "stateMutability": "nonpayable",
        "inputs": [
            {"name": "amount", "type": "uint256"},
            {"name": "destinationChain", "type": "string"},
            {"name": "destinationAddress", "type": "string"},
            {"name": "ref", "type": "string"}
        ],
        "outputs": []
    },
    {
        "type": "function",
        "name": "bridgeOutMint",
        "stateMutability": "nonpayable",
        "inputs": [
            {"name": "to", "type": "address"},
            {"name": "amount", "type": "uint256"},
            {"name": "destinationChain", "type": "string"},
            {"name": "destinationAddress", "type": "string"},
            {"name": "ref", "type": "string"}
        ],
        "outputs": []
    },
    {
        "type": "function",
        "name": "bridgeL2",
        "stateMutability": "nonpayable",
        "inputs": [
            {"name": "amount", "type": "uint256"},
            {"name": "destinationChain", "type": "string"},
            {"name": "destinationAddress", "type": "string"},
            {"name": "ref", "type": "string"}
        ],
        "outputs": []
    },
    {
        "type": "function",
        "name": "bridgeL2Mint",
        "stateMutability": "nonpayable",
        "inputs": [
            {"name": "to", "type": "address"},
            {"name": "amount", "type": "uint256"},
            {"name": "destinationChain", "type": "string"},
            {"name": "destinationAddress", "type": "string"},
            {"name": "ref", "type": "string"}
        ],
        "outputs": []
    },
    {
        "type": "function",
        "name": "setUsdPrice",
        "stateMutability": "nonpayable",
        "inputs": [
            {"name": "newPrice", "type": "uint256"}
        ],
        "outputs": []
    },
    {
        "type": "function",
        "name": "mintUnsafe",
        "stateMutability": "nonpayable",
        "inputs": [
            {"name": "to", "type": "address"},
            {"name": "amount", "type": "uint256"}
        ],
        "outputs": []
    },
    {
        "type": "function",
        "name": "burnForClaim",
        "stateMutability": "nonpayable",
        "inputs": [
            {"name": "amount", "type": "uint256"},
            {"name": "ref", "type": "string"}
        ],
        "outputs": []
    },
    {
        "type": "function",
        "name": "settleClaim",
        "stateMutability": "nonpayable",
        "inputs": [
            {"name": "user", "type": "address"},
            {"name": "amount", "type": "uint256"},
            {"name": "ref", "type": "string"}
        ],
        "outputs": []
    },

    # ---------------- BROADCAST ----------------
    {
        "type": "function",
        "name": "executeBroadcast",
        "stateMutability": "nonpayable",
        "inputs": [
            {"name": "broadcastId", "type": "uint256"}
        ],
        "outputs": []
    },

    # ---------------- VIEWS ----------------
    {
        "type": "function",
        "name": "balanceOf",
        "stateMutability": "view",
        "inputs": [
            {"name": "account", "type": "address"}
        ],
        "outputs": [
            {"type": "uint256"}
        ]
    },
    {
        "type": "function",
        "name": "balanceOfUSD",
        "stateMutability": "view",
        "inputs": [
            {"name": "account", "type": "address"}
        ],
        "outputs": [
            {"type": "uint256"}
        ]
    },
    {
        "type": "function",
        "name": "oraclePriceETHUSD",
        "stateMutability": "view",
        "inputs": [],
        "outputs": [
            {"type": "uint256"}
        ]
    },
    {
        "type": "function",
        "name": "tokenURI",
        "stateMutability": "view",
        "inputs": [],
        "outputs": [
            {"type": "string"}
        ]
    },
    {
        "type": "function",
        "name": "getLogoURI",
        "stateMutability": "view",
        "inputs": [],
        "outputs": [
            {"type": "string"}
        ]
    },
    {
        "type": "receive",
        "stateMutability": "payable"
    }
]

# =========================================================
# WEB3 INIT
# =========================================================
w3 = Web3(Web3.HTTPProvider(RPC_URL))
if not w3.is_connected():
    print("❌ Web3 not connected")
    sys.exit(1)

account = Account.from_key(PRIVATE_KEY)
SENDER = account.address
contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=ABI)

# =========================================================
# TX HELPERS
# =========================================================
def get_nonce():
    return w3.eth.get_transaction_count(SENDER, "pending")

def sign_and_send(tx):
    signed = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    return tx_hash.hex(), receipt

# =========================================================
# CONTRACT FUNCTIONS
# =========================================================
def deposit_eth(amount_wei: int):
    tx = {
        "to": CONTRACT_ADDRESS,
        "value": amount_wei,
        "gas": 80_000,
        "gasPrice": w3.eth.gas_price,
        "nonce": get_nonce(),
        "chainId": CHAIN_ID,
    }
    tx_hash, receipt = sign_and_send(tx)
    print("💰 ETH deposited")
    print("   TX:", tx_hash)
    print("   Block:", receipt.blockNumber)

def oracle_swap(amount_wei: int, ref: str):
    fn = contract.functions.oracleSwapETHToUSD(SENDER, amount_wei, ref)
    estimated_gas = fn.estimate_gas({"from": SENDER})  # NO VALUE
    tx = fn.build_transaction({
        "from": SENDER,
        "nonce": get_nonce(),
        "gas": estimated_gas + 80_000,
        "gasPrice": w3.eth.gas_price,
        "chainId": CHAIN_ID,
    })
    tx_hash, receipt = sign_and_send(tx)
    print("🔁 Oracle swap executed")
    print("   TX:", tx_hash)
    print("   Block:", receipt.blockNumber)

def bridge_out(amount: int, chain: str, addr: str, ref: str):
    fn = contract.functions.bridgeOut(amount, chain, addr, ref)
    estimated_gas = fn.estimate_gas({"from": SENDER})
    tx = fn.build_transaction({
        "from": SENDER,
        "nonce": get_nonce(),
        "gas": estimated_gas + 50_000,
        "gasPrice": w3.eth.gas_price,
        "chainId": CHAIN_ID,
    })
    tx_hash, receipt = sign_and_send(tx)
    print("🌉 BridgeOut executed (burn)")
    print("   TX:", tx_hash)

def bridge_out_mint(to: str, amount: int, chain: str, addr: str, ref: str):
    fn = contract.functions.bridgeOutMint(to, amount, chain, addr, ref)
    estimated_gas = fn.estimate_gas({"from": SENDER})
    tx = fn.build_transaction({
        "from": SENDER,
        "nonce": get_nonce(),
        "gas": estimated_gas + 50_000,
        "gasPrice": w3.eth.gas_price,
        "chainId": CHAIN_ID,
    })
    tx_hash, receipt = sign_and_send(tx)
    print("⚠️ BridgeOutMint executed (mint)")
    print("   TX:", tx_hash)

def bridge_l2(amount: int, chain: str, addr: str, ref: str):
    fn = contract.functions.bridgeL2(amount, chain, addr, ref)
    estimated_gas = fn.estimate_gas({"from": SENDER})
    tx = fn.build_transaction({
        "from": SENDER,
        "nonce": get_nonce(),
        "gas": estimated_gas + 50_000,
        "gasPrice": w3.eth.gas_price,
        "chainId": CHAIN_ID,
    })
    tx_hash, receipt = sign_and_send(tx)
    print("🌉 BridgeL2 executed (burn)")
    print("   TX:", tx_hash)

def bridge_l2_mint(to: str, amount: int, chain: str, addr: str, ref: str):
    fn = contract.functions.bridgeL2Mint(to, amount, chain, addr, ref)
    estimated_gas = fn.estimate_gas({"from": SENDER})
    tx = fn.build_transaction({
        "from": SENDER,
        "nonce": get_nonce(),
        "gas": estimated_gas + 50_000,
        "gasPrice": w3.eth.gas_price,
        "chainId": CHAIN_ID,
    })
    tx_hash, receipt = sign_and_send(tx)
    print("⚠️ BridgeL2Mint executed (mint)")
    print("   TX:", tx_hash)

def set_usd_price(price: int):
    fn = contract.functions.setUsdPrice(price)
    estimated_gas = fn.estimate_gas({"from": SENDER})
    tx = fn.build_transaction({
        "from": SENDER,
        "nonce": get_nonce(),
        "gas": estimated_gas + 40_000,
        "gasPrice": w3.eth.gas_price,
        "chainId": CHAIN_ID,
    })
    tx_hash, receipt = sign_and_send(tx)
    print("💲 USD price updated")
    print("   TX:", tx_hash)

def mint_unsafe(to: str, amount: int):
    fn = contract.functions.mintUnsafe(to, amount)
    estimated_gas = fn.estimate_gas({"from": SENDER})
    tx = fn.build_transaction({
        "from": SENDER,
        "nonce": get_nonce(),
        "gas": estimated_gas + 50_000,
        "gasPrice": w3.eth.gas_price,
        "chainId": CHAIN_ID,
    })
    tx_hash, receipt = sign_and_send(tx)
    print("⚠️ MintUnsafe executed")
    print("   TX:", tx_hash)

def burn_for_claim(amount: int, ref: str):
    fn = contract.functions.burnForClaim(amount, ref)
    estimated_gas = fn.estimate_gas({"from": SENDER})
    tx = fn.build_transaction({
        "from": SENDER,
        "nonce": get_nonce(),
        "gas": estimated_gas + 40_000,
        "gasPrice": w3.eth.gas_price,
        "chainId": CHAIN_ID,
    })
    tx_hash, receipt = sign_and_send(tx)
    print("🔥 Claim created")
    print("   TX:", tx_hash)

def settle_claim(user: str, amount: int, ref: str):
    fn = contract.functions.settleClaim(user, amount, ref)
    estimated_gas = fn.estimate_gas({"from": SENDER})
    tx = fn.build_transaction({
        "from": SENDER,
        "nonce": get_nonce(),
        "gas": estimated_gas + 40_000,
        "gasPrice": w3.eth.gas_price,
        "chainId": CHAIN_ID,
    })
    tx_hash, receipt = sign_and_send(tx)
    print("✅ Claim settled")
    print("   TX:", tx_hash)

def token_uri():
    uri = contract.functions.tokenURI().call()
    print("📝 tokenURI:", uri)
    return uri

def get_logo_uri():
    uri = contract.functions.getLogoURI().call()
    print("🖼️ Logo URI:", uri)
    return uri 

def execute_broadcast(broadcast_id: int):
    fn = contract.functions.executeBroadcast(broadcast_id)
    estimated_gas = fn.estimate_gas({"from": SENDER})

    tx = fn.build_transaction({
        "from": SENDER,
        "nonce": get_nonce(),
        "gas": estimated_gas + 40_000,
        "gasPrice": w3.eth.gas_price,
        "chainId": CHAIN_ID,
    })

    tx_hash, receipt = sign_and_send(tx)
    print("📡 Broadcast executed")
    print("   Broadcast ID:", broadcast_id)
    print("   TX:", tx_hash)
    print("   Block:", receipt.blockNumber)


# =========================================================
# MENU LOOP
# =========================================================
def menu():
    print("""
========= eUSDC1 RELAYER =========
1) Deposit ETH
2) Oracle Swap ETH → USD
3) Bridge Out (burn)
4) Bridge Out Mint (mint, OWNER)
5) Bridge L2 (burn)
6) Bridge L2 Mint (mint, OWNER)
7) Set USD Price (OWNER)
8) Mint Unsafe (OWNER)
9) Burn For Claim
10) Settle Claim (OWNER)
11) View Balances
12) tokenURI
13) Logo URI
14) Execute Broadcast (OWNER) 
15) Exit
""")
    return input("Select: ").strip()

def main():
    print("🚀 eUSDC1 RELAYER STARTED")
    print("Relayer:", SENDER)
    print("Contract:", CONTRACT_ADDRESS)

    while True:
        c = menu()

        if c == "1":
            eth = float(input("ETH amount: "))
            deposit_eth(w3.to_wei(eth, "ether"))
        elif c == "2":
            eth = float(input("ETH amount (for oracle swap parameter): "))
            ref = input("Ref: ") or "RELAYER"
            oracle_swap(w3.to_wei(eth, "ether"), ref)
        elif c == "3":
            amt = int(input("Token amount: "))
            chain = input("Destination chain: ")
            addr = input("Destination address: ")
            ref = input("Ref: ") or "BRIDGE"
            bridge_out(amt, chain, addr, ref)
        elif c == "4":
            to = input("Mint to address: ")
            amt = int(input("Amount: "))
            chain = input("Destination chain: ")
            addr = input("Destination address: ")
            ref = input("Ref: ") or "BRIDGE"
            bridge_out_mint(to, amt, chain, addr, ref)
        elif c == "5":
            amt = int(input("Token amount: "))
            chain = input("Destination chain: ")
            addr = input("Destination address: ")
            ref = input("Ref: ") or "L2BRIDGE"
            bridge_l2(amt, chain, addr, ref)
        elif c == "6":
            to = input("Mint to address: ")
            amt = int(input("Amount: "))
            chain = input("Destination chain: ")
            addr = input("Destination address: ")
            ref = input("Ref: ") or "L2BRIDGE"
            bridge_l2_mint(to, amt, chain, addr, ref)
        elif c == "7":
            price = int(input("New USD price (raw): "))
            set_usd_price(price)
        elif c == "8":
            to = input("Mint to address: ")
            amt = int(input("Amount: "))
            mint_unsafe(to, amt)
        elif c == "9":
            amt = int(input("Burn amount: "))
            ref = input("Ref: ") or "CLAIM"
            burn_for_claim(amt, ref)
        elif c == "10":
            user = input("User address: ")
            amt = int(input("Amount: "))
            ref = input("Ref: ") or "SETTLED"
            settle_claim(user, amt, ref)
        elif c == "11":
            print("Token Balance:", contract.functions.balanceOf(SENDER).call())
            print("USD Balance:", contract.functions.balanceOfUSD(SENDER).call())
            print("Oracle ETH/USD:", contract.functions.oraclePriceETHUSD().call())
        elif c == "12":
            token_uri()
        elif c == "13":
            get_logo_uri()
        elif c == "14":
            bid = int(input("Broadcast ID: "))
            execute_broadcast(bid)
        elif c == "15":
            print("👋 Exit")
            break
        else:
            print("❌ Invalid option")

if __name__ == "__main__":
    main()


