import json
import logging
from pathlib import Path

from algokit_utils import AlgorandClient
from algosdk.transaction import AssetCreateTxn
from dotenv import load_dotenv

logging.basicConfig(
    level=logging.DEBUG, format="%(asctime)s %(levelname)-10s: %(message)s"
)
logger = logging.getLogger(__name__)

def main() -> None:
    load_dotenv()
    
    # Setup AlgorandClient (will use localnet or testnet based on .env)
    algorand = AlgorandClient.default_localnet()
    
    # Getting deployer account from localnet (use from_environment for testnet later)
    deployer = algorand.account.localnet_dispenser()
    
    logger.info(f"Connected to Algorand network. Deployer address: {deployer.address}")
    
    # Create the mUSD ASA
    amount = 1_000_000_000 * 1_000_000  # 1 Billion with 6 decimals
    
    logger.info("Deploying mUSD ASA...")
    sp = algorand.client.algod.suggested_params()
    
    txn = AssetCreateTxn(
        sender=deployer.address,
        sp=sp,
        total=amount,
        decimals=6,
        default_frozen=False,
        manager=deployer.address,
        reserve=deployer.address,
        freeze=deployer.address,
        clawback=deployer.address,
        unit_name="mUSD",
        asset_name="mUSD",
        url="https://molfi.io",
    )
    
    signed_txn = txn.sign(deployer.private_key)
    txid = algorand.client.algod.send_transaction(signed_txn)
    logger.info(f"Transaction sent: {txid}")
    
    result = algorand.client.algod.pending_transaction_info(txid)
    # Wait for confirmation
    while result.get("confirmed-round", 0) == 0:
        logger.info("Waiting for confirmation...")
        algorand.client.algod.status_after_block(sp.first + 1)
        result = algorand.client.algod.pending_transaction_info(txid)
        
    asset_id = result["asset-index"]
    logger.info(f"Successfully deployed mUSD ASA! Asset ID: {asset_id}")
    
    # Save the Asset ID to deployed_ids.json at the workspace root
    root_dir = Path(__file__).resolve().parent.parent.parent.parent
    deployed_ids_file = root_dir / "deployed_ids.json"
    
    data = {}
    if deployed_ids_file.exists():
        with open(deployed_ids_file, "r") as f:
            data = json.load(f)
            
    data["NEXT_PUBLIC_MUSD_ASSET_ID"] = asset_id
    
    with open(deployed_ids_file, "w") as f:
        json.dump(data, f, indent=4)
        
    logger.info(f"Saved to {deployed_ids_file}")

if __name__ == "__main__":
    main()
